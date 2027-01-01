"""Iranian Churn classification with documented feature timing and sensitivity."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

SOURCE = "https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset"
PRIMARY = ["Call Failure", "Complains", "Subscription Length", "Charge Amount",
           "Seconds of Use", "Frequency of use", "Frequency of SMS",
           "Distinct Called Numbers", "Age Group", "Tariff Plan"]
CATEGORICAL = ["Complains", "Charge Amount", "Age Group", "Tariff Plan"]


def load_churn(path: Path) -> tuple[pd.DataFrame, dict]:
    """Load the official CSV without altering source rows."""
    meta = {"source": SOURCE, "doi": "10.24432/C5JW3Z", "file": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "read_at_utc": datetime.now(timezone.utc).isoformat()}
    if path.suffix.lower() == ".zip":
        with ZipFile(path) as archive:
            data = archive.read("Customer Churn.csv")
    else:
        data = path.read_bytes()
    frame = pd.read_csv(BytesIO(data))
    frame.columns = [" ".join(str(c).split()) for c in frame]
    required = set(PRIMARY + ["Status", "Age", "Customer Value", "Churn"])
    if required - set(frame):
        raise ValueError(f"Missing churn columns: {sorted(required - set(frame))}")
    meta.update(member="Customer Churn.csv", member_sha256=hashlib.sha256(data).hexdigest(),
                rows=len(frame), columns=list(frame))
    return frame, meta


def parse_target(target: pd.Series) -> pd.Series:
    """Validate the documented binary outcome."""
    y = pd.to_numeric(target, errors="coerce")
    if y.isna().any() or not y.isin([0, 1]).all() or y.nunique() != 2:
        raise ValueError("Churn must contain both binary classes")
    return y.astype(int)


def profile_audit(frame: pd.DataFrame, columns: list[str], target: str = "Churn") -> dict:
    """Separate exact duplicate rows from conflicting feature profiles."""
    groups = frame.groupby(columns, dropna=False)[target].agg(["size", "nunique"])
    return {"rows": len(frame), "exact_duplicate_rows": int(frame.duplicated().sum()),
            "repeated_profiles": int((groups["size"] > 1).sum()),
            "conflicting_profiles": int(((groups["size"] > 1) & (groups["nunique"] > 1)).sum()),
            "missing_by_column": frame.isna().sum().astype(int).to_dict()}


def fit_score(x: pd.DataFrame, y: pd.Series, train: list, test: list,
              model_type: str = "logistic") -> tuple[dict, pd.DataFrame, list]:
    """Fit training-only preprocessing and evaluate a held-out partition."""
    import numpy as np
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                                 confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    if y.iloc[train].nunique() != 2 or y.iloc[test].nunique() != 2:
        raise ValueError("Both splits need both classes")
    cats = [c for c in x if c in CATEGORICAL]
    nums = [c for c in x if c not in cats]
    transforms = []
    if nums:
        transforms.append(("numeric", Pipeline([("impute", SimpleImputer(strategy="median")),
                                               ("scale", StandardScaler())]), nums))
    if cats:
        transforms.append(("categorical", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                                                   ("encode", OneHotEncoder(handle_unknown="ignore"))]), cats))
    estimator = (LogisticRegression(max_iter=1000, random_state=42) if model_type == "logistic"
                 else RandomForestClassifier(n_estimators=150, min_samples_leaf=5, random_state=42, n_jobs=1))
    model = Pipeline([("preprocess", ColumnTransformer(transforms)), ("model", estimator)])
    model.fit(x.iloc[train], y.iloc[train])
    prob = model.predict_proba(x.iloc[test])[:, 1]
    actual = y.iloc[test].to_numpy()
    pred = (prob >= .5).astype(int)
    k = max(1, len(test) // 10)
    captured = int(actual[np.argsort(-prob, kind="stable")[:k]].sum())
    metrics = {"prevalence": float(actual.mean()), "accuracy": accuracy_score(actual, pred),
               "precision": precision_score(actual, pred, zero_division=0), "recall": recall_score(actual, pred, zero_division=0),
               "f1": f1_score(actual, pred, zero_division=0), "roc_auc": roc_auc_score(actual, prob),
               "average_precision": average_precision_score(actual, prob), "brier": brier_score_loss(actual, prob),
               "top_k_precision": captured / k, "top_k_recall": captured / int(actual.sum()),
               "recall_at_03": recall_score(actual, prob >= .3, zero_division=0)}
    from sklearn.inspection import permutation_importance
    importance = permutation_importance(model, x.iloc[test], actual, scoring="average_precision",
                                        n_repeats=3, random_state=42).importances_mean
    table = pd.DataFrame({"feature": x.columns, "permutation_ap_drop": importance})
    return metrics, table.sort_values("permutation_ap_drop", ascending=False), confusion_matrix(actual, pred).tolist()


def train_and_evaluate(features: pd.DataFrame, target: pd.Series, seed: int = 42):
    """Evaluate a generic numeric fixture on a stratified holdout."""
    from sklearn.model_selection import train_test_split
    y = parse_target(target)
    x = features.apply(pd.to_numeric, errors="raise")
    if x.empty:
        raise ValueError("Empty feature matrix")
    train, test = train_test_split(list(range(len(y))), test_size=.25, random_state=seed, stratify=y)
    return fit_score(x, y, train, test)


def run(frame: pd.DataFrame, output: Path, metadata: dict | None = None) -> dict:
    """Compare primary and sensitivity models on disjoint profile groups."""
    from sklearn.model_selection import StratifiedGroupKFold
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    y = parse_target(frame.Churn)
    x = frame[PRIMARY].apply(pd.to_numeric, errors="raise")
    groups = pd.util.hash_pandas_object(x, index=False)
    train, test = next(StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=42).split(x, y, groups))
    assert not set(groups.iloc[train]) & set(groups.iloc[test])
    output.mkdir(parents=True, exist_ok=True)
    results, matrices = [], {}
    for label, predictors, model in [
        ("primary_logistic", x, "logistic"), ("primary_forest", x, "forest"),
        ("sensitivity_with_ambiguous", frame[PRIMARY + ["Status", "Customer Value"]], "logistic")]:
        metrics, importance, matrix = fit_score(predictors, y, list(train), list(test), model)
        results.append({"model": label, **metrics})
        matrices[label] = matrix
        importance.to_csv(output / f"{label}_importance.csv", index=False)
    audit = profile_audit(frame, PRIMARY)
    info = (metadata or {}) | {"primary_features": PRIMARY, "excluded": ["Status", "Customer Value", "Age"],
                              "profile_audit": audit, "train_rows": len(train), "test_rows": len(test),
                              "split": "stratified grouped by primary feature profile"}
    (output / "source_metadata.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    (output / "confusion_matrices.json").write_text(json.dumps(matrices, indent=2), encoding="utf-8")
    result = pd.DataFrame(results)
    result.to_csv(output / "model_metrics.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(result.model, result.average_precision)
    ax.set(title="Iranian churn | grouped holdout", ylabel="Average precision", ylim=(0, 1))
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(output / "model_comparison.png", dpi=150)
    plt.close(fig)
    (output / "executive_report.md").write_text(
        f"# Iranian churn analysis\n\n{len(frame):,} customers, {y.mean():.2%} churn.\n\n"
        + "\n".join(f"- {r['model']}: average precision {r['average_precision']:.3f}, ROC-AUC {r['roc_auc']:.3f}." for r in results)
        + "\n\nThe sensitivity model includes ambiguous fields. Associations are not causal. "
          "One historical Iranian provider cannot establish performance in Portugal.\n", encoding="utf-8")
    return {"metrics": results, "audit": audit}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("projects/05-telecom-customer-churn/outputs"))
    args = parser.parse_args()
    frame, metadata = load_churn(args.input)
    print(run(frame, args.output, metadata)["metrics"])


if __name__ == "__main__":
    main()
