"""Historical Portuguese bank campaign analysis with out-of-time evaluation."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

SOURCE = "https://archive.ics.uci.edu/dataset/222/bankmarketing"
MEMBER = "bank-additional/bank-additional-full.csv"


def load_bank(path: Path) -> tuple[pd.DataFrame, dict]:
    """Read the chronological full additional variant from the official archive."""
    meta = {"source": SOURCE, "doi": "10.24432/C5K306", "file": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "read_at_utc": datetime.now(timezone.utc).isoformat()}
    if path.suffix.lower() == ".zip":
        with ZipFile(path) as outer:
            if "bank-additional.zip" not in outer.namelist():
                raise ValueError("Missing bank-additional.zip")
            with ZipFile(BytesIO(outer.read("bank-additional.zip"))) as inner:
                data = inner.read(MEMBER)
    else:
        data = path.read_bytes()
    frame = pd.read_csv(BytesIO(data), sep=";")
    if not {"age", "pdays", "duration", "y"}.issubset(frame):
        raise ValueError("Expected semicolon-delimited bank marketing schema")
    meta.update(member=MEMBER if path.suffix.lower() == ".zip" else path.name,
                member_sha256=hashlib.sha256(data).hexdigest(),
                rows=len(frame), columns=list(frame.columns), variant="bank-additional-full" if path.suffix.lower() == ".zip" else "local, verify ordering")
    return frame, meta


def prepare_xy(frame: pd.DataFrame, sentinel: int | None = None) -> tuple[pd.DataFrame, pd.Series]:
    """Map the outcome and exclude post-call duration from all predictors."""
    targets = [c for c in frame if str(c).strip().lower() in {"y", "target"}]
    if len(targets) != 1:
        raise ValueError("Expected exactly one target column")
    y = frame[targets[0]].astype("string").str.strip().str.lower().map({"yes": 1, "no": 0, "1": 1, "0": 0})
    if y.isna().any():
        raise ValueError("Target contains invalid values")
    x = frame.drop(columns=targets).copy()
    x = x.drop(columns=[c for c in x if str(c).strip().lower() == "duration"])
    if sentinel is not None and "pdays" in x:
        x["previously_contacted"] = x.pdays.ne(sentinel).astype(int)
        x["pdays"] = x.pdays.mask(x.pdays.eq(sentinel))
    if "campaign" in x:
        x["prior_campaign_contacts"] = (x.campaign - 1).clip(lower=0)
        x = x.drop(columns="campaign")
    assert "duration" not in {str(c).strip().lower() for c in x}
    return x, y.astype(int)


def evaluate(x: pd.DataFrame, y: pd.Series, train: list, test: list,
             diagnostics: Path | None = None) -> tuple[dict, list]:
    """Fit preprocessing only on training rows and score a held-out partition."""
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                                 confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score,
                                 precision_recall_curve)
    from sklearn.calibration import calibration_curve
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    if y.iloc[train].nunique() != 2 or y.iloc[test].nunique() != 2:
        raise ValueError("Both partitions must contain both classes")
    numeric = x.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in x if c not in numeric]
    transforms = []
    if numeric:
        transforms.append(("numeric", Pipeline([("impute", SimpleImputer(strategy="median")),
                                               ("scale", StandardScaler())]), numeric))
    if categorical:
        transforms.append(("categorical", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                                                   ("encode", OneHotEncoder(handle_unknown="ignore"))]), categorical))
    model = Pipeline([("preprocess", ColumnTransformer(transforms)),
                      ("model", LogisticRegression(max_iter=1000, random_state=42))])
    model.fit(x.iloc[train], y.iloc[train])
    probability = model.predict_proba(x.iloc[test])[:, 1]
    actual = y.iloc[test].to_numpy()
    predicted = (probability >= .5).astype(int)
    k = max(1, len(test) // 10)
    import numpy as np
    top = np.argsort(-probability, kind="stable")[:k]
    captured = int(actual[top].sum())
    metrics = {"train_rows": len(train), "test_rows": len(test), "prevalence": float(actual.mean()),
               "accuracy": accuracy_score(actual, predicted), "precision": precision_score(actual, predicted, zero_division=0),
               "recall": recall_score(actual, predicted, zero_division=0), "f1": f1_score(actual, predicted, zero_division=0),
               "roc_auc": roc_auc_score(actual, probability), "average_precision": average_precision_score(actual, probability),
               "brier": brier_score_loss(actual, probability), "top_k": k, "top_k_precision": captured / k,
               "top_k_recall": captured / int(actual.sum())}
    if diagnostics is not None:
        precision, recall, thresholds = precision_recall_curve(actual, probability)
        pd.DataFrame({"precision": precision, "recall": recall,
                      "threshold": [*thresholds, float("nan")]}).to_csv(
                          diagnostics.with_name(diagnostics.name + "_pr.csv"), index=False)
        observed, predicted_mean = calibration_curve(actual, probability, n_bins=10, strategy="quantile")
        pd.DataFrame({"mean_predicted": predicted_mean, "observed_rate": observed}).to_csv(
            diagnostics.with_name(diagnostics.name + "_calibration.csv"), index=False)
        thresholds_report = []
        for threshold in (.3, .5, .7):
            decision = probability >= threshold
            thresholds_report.append({"threshold": threshold, "precision": precision_score(actual, decision, zero_division=0),
                                      "recall": recall_score(actual, decision, zero_division=0)})
        pd.DataFrame(thresholds_report).to_csv(diagnostics.with_name(diagnostics.name + "_thresholds.csv"), index=False)
    return metrics, confusion_matrix(actual, predicted, labels=[0, 1]).tolist()


def train_baseline(x: pd.DataFrame, y: pd.Series, seed: int = 42) -> tuple[dict, list]:
    from sklearn.model_selection import train_test_split
    train, test = train_test_split(list(range(len(y))), test_size=.25, random_state=seed, stratify=y)
    return evaluate(x, y, train, test)


def run(frame: pd.DataFrame, output: Path, chronological: bool = False, metadata: dict | None = None) -> dict:
    """Write segment summaries and fixed-threshold model evaluations."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    output.mkdir(parents=True, exist_ok=True)
    x, y = prepare_xy(frame, sentinel=999 if chronological else None)
    from sklearn.model_selection import train_test_split
    train, test = train_test_split(list(range(len(y))), test_size=.25, random_state=42, stratify=y)
    metrics, matrix = evaluate(x, y, train, test, output / "random")
    results = [{"split": "stratified_random", **metrics}]
    matrices = {"stratified_random": matrix}
    if chronological:
        cut = int(len(y) * .75)
        temporal, matrix = evaluate(x, y, list(range(cut)), list(range(cut, len(y))), output / "temporal")
        results.append({"split": "chronological_last_quarter", **temporal})
        matrices["chronological_last_quarter"] = matrix
    for col in ["job", "education", "month", "poutcome", "contact"]:
        if col in frame:
            frame.assign(response=y).groupby(col, dropna=False).response.agg(["size", "sum", "mean"]).to_csv(output / f"response_by_{col}.csv")
    unknown = {c: int(frame[c].astype(str).eq("unknown").sum()) for c in frame}
    pd.DataFrame(results).to_csv(output / "model_metrics.csv", index=False)
    (output / "confusion_matrices.json").write_text(json.dumps(matrices, indent=2), encoding="utf-8")
    info = (metadata or {}) | {"unknown_counts": unknown, "predictors": list(x.columns),
                              "rows": len(frame), "positive_rate": float(y.mean())}
    (output / "source_metadata.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(7, 4))
    result = pd.DataFrame(results)
    ax.bar(result["split"], result.average_precision)
    ax.set(title="Bank campaign | held-out average precision", ylabel="Average precision", ylim=(0, 1))
    fig.tight_layout()
    fig.savefig(output / "model_comparison.png", dpi=150)
    plt.close(fig)
    (output / "executive_report.md").write_text(
        f"# Bank campaign analysis\n\n{len(frame):,} contacts, {y.mean():.2%} positive responses.\n\n"
        + "\n".join(f"- {r['split']} held-out average precision {r['average_precision']:.3f}, ROC-AUC {r['roc_auc']:.3f}." for r in results)
        + "\n\nHistorical data from one bank. Duration is excluded. Metrics describe ranking, not causal campaign impact. "
          "Threshold 0.5 is fixed; top-decile metrics assume a capacity constraint.\n", encoding="utf-8")
    return {"metrics": results, "confusion_matrices": matrices}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--chronological", action="store_true", help="Assert documented full additional source order")
    parser.add_argument("--output", type=Path, default=Path("projects/04-portuguese-bank-marketing/outputs"))
    args = parser.parse_args()
    frame, metadata = load_bank(args.input)
    if args.chronological and metadata["variant"] != "bank-additional-full":
        parser.error("Chronological mode requires the verified full additional archive")
    print(run(frame, args.output, args.chronological, metadata)["metrics"])


if __name__ == "__main__":
    main()
