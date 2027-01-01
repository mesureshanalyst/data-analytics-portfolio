"""Synthetic experiment planning and analysis for independent binary outcomes."""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

LABEL = "Synthetic educational experiment — no real product outcomes"


def wilson_interval(successes: int, n: int, alpha: float = .05) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n <= 0 or not 0 <= successes <= n or not 0 < alpha < 1:
        raise ValueError("Invalid binomial counts or alpha")
    z = norm.ppf(1 - alpha / 2)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0., centre - half), min(1., centre + half)


def two_proportion_test(x1: int, n1: int, x2: int, n2: int, alpha: float = .05) -> dict:
    """Two-sided pooled z test and Newcombe score interval for the difference."""
    ci1, ci2 = wilson_interval(x1, n1, alpha), wilson_interval(x2, n2, alpha)
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se if se else 0.
    p = float(2 * norm.sf(abs(z))) if se else 1.
    delta = p2 - p1
    low = delta - math.hypot(p2 - ci2[0], ci1[1] - p1)
    high = delta + math.hypot(ci2[1] - p2, p1 - ci1[0])
    return {"control_rate": p1, "variant_rate": p2, "absolute_lift": delta,
            "relative_lift": p2 / p1 - 1 if p1 else None, "z_statistic": z,
            "p_value_two_sided": p, "control_ci_low": ci1[0], "control_ci_high": ci1[1],
            "variant_ci_low": ci2[0], "variant_ci_high": ci2[1],
            "difference_ci_low": max(-1., low), "difference_ci_high": min(1., high),
            "statistically_significant": p < alpha}


def sample_ratio_check(control: int, variant: int, variant_share: float = .5, alpha: float = .01) -> dict:
    """Pearson sample-ratio mismatch diagnostic on assigned units."""
    if min(control, variant) < 0 or control + variant == 0 or not 0 < variant_share < 1 or not 0 < alpha < 1:
        raise ValueError("Invalid assignment counts or allocation")
    total = control + variant
    expected = [total * (1 - variant_share), total * variant_share]
    statistic = sum((o - e) ** 2 / e for o, e in zip([control, variant], expected))
    p = float(chi2.sf(statistic, 1))
    return {"chi_square": statistic, "p_value": p, "mismatch": p < alpha,
            "minimum_expected_count": min(expected)}


def approximate_sample_size(baseline: float, variant: float, alpha: float = .05,
                            power: float = .8, ratio: float = 1.) -> int:
    """Approximate control size; ratio is variant size divided by control size."""
    if not (0 < baseline < 1 and 0 < variant < 1 and baseline != variant):
        raise ValueError("Rates must be distinct and between zero and one")
    if not (0 < alpha < 1 and 0 < power < 1 and ratio > 0):
        raise ValueError("Invalid alpha, power or allocation ratio")
    pooled = (baseline + ratio * variant) / (1 + ratio)
    numerator = (norm.ppf(1 - alpha / 2) * math.sqrt(pooled * (1 - pooled) * (1 + 1 / ratio))
                 + norm.ppf(power) * math.sqrt(baseline * (1 - baseline) + variant * (1 - variant) / ratio)) ** 2
    return math.ceil(numerator / (variant - baseline) ** 2)


def simulate(control_rate: float, variant_rate: float, n: int, seed: int = 42) -> dict:
    """Simulate a fixed-horizon equal-allocation experiment."""
    if not (0 <= control_rate <= 1 and 0 <= variant_rate <= 1 and n > 0):
        raise ValueError("Rates must be in [0,1] and n must be positive")
    rng = np.random.default_rng(seed)
    x1, x2 = int(rng.binomial(n, control_rate)), int(rng.binomial(n, variant_rate))
    return two_proportion_test(x1, n, x2, n) | {
        "control_conversions": x1, "variant_conversions": x2, "users_per_group": n}


def simulated_power(p1: float, p2: float, n1: int, n2: int, repetitions: int = 2000, seed: int = 42) -> float:
    """Estimate rejection frequency under a specified data-generating model."""
    if not (0 <= p1 <= 1 and 0 <= p2 <= 1 and min(n1, n2, repetitions) > 0):
        raise ValueError("Invalid simulation parameters")
    rng = np.random.default_rng(seed)
    a, b = rng.binomial(n1, p1, repetitions), rng.binomial(n2, p2, repetitions)
    pooled = (a + b) / (n1 + n2)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = np.divide(b / n2 - a / n1, se, out=np.zeros(repetitions), where=se > 0)
    return float((np.abs(z) > norm.ppf(.975)).mean())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=float, default=.10)
    parser.add_argument("--variant", type=float, default=.112)
    parser.add_argument("--users-per-group", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--minimum-worthwhile-lift", type=float, default=.01,
                        help="Prespecified absolute conversion-rate difference")
    parser.add_argument("--output", type=Path, default=Path("projects/07-ab-testing/outputs"))
    args = parser.parse_args()
    if not 0 <= args.minimum_worthwhile_lift <= 1:
        parser.error("minimum worthwhile lift must be in [0,1]")
    result = simulate(args.baseline, args.variant, args.users_per_group, args.seed)
    result["minimum_worthwhile_lift"] = args.minimum_worthwhile_lift
    result["exceeds_worthwhile_lift"] = result["absolute_lift"] >= args.minimum_worthwhile_lift
    result["planned_control_n"] = (approximate_sample_size(args.baseline, args.variant)
                                   if 0 < args.baseline < 1 and 0 < args.variant < 1
                                   and args.baseline != args.variant else None)
    result["sample_ratio_p"] = sample_ratio_check(args.users_per_group, args.users_per_group)["p_value"]
    result["simulated_power"] = simulated_power(args.baseline, args.variant, args.users_per_group,
                                                args.users_per_group, seed=args.seed)
    result["simulated_type_i"] = simulated_power(args.baseline, args.baseline, args.users_per_group,
                                               args.users_per_group, seed=args.seed)
    result["label"] = LABEL
    args.output.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([result]).to_csv(args.output / "synthetic_ab_test_results.csv", index=False)
    sensitivity = []
    for baseline in (.05, .10, .20):
        for lift in (.005, .01, .02):
            for ratio in (.5, 1., 2.):
                n = approximate_sample_size(baseline, baseline + lift, ratio=ratio)
                sensitivity.append({"baseline": baseline, "absolute_mde": lift, "variant_control_ratio": ratio,
                                    "control_n": n, "variant_n": math.ceil(n * ratio), "label": LABEL})
    table = pd.DataFrame(sensitivity)
    table.to_csv(args.output / "planning_sensitivity.csv", index=False)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4))
    for baseline, group in table.loc[table.variant_control_ratio.eq(1)].groupby("baseline"):
        ax.plot(group.absolute_mde * 100, group.control_n, marker="o", label=f"Baseline {baseline:.0%}")
    ax.set(title="Synthetic planning | equal allocation", xlabel="Absolute effect (percentage points)",
           ylabel="Approximate users per group")
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.output / "sample_size_sensitivity.png", dpi=150)
    plt.close(fig)
    (args.output / "executive_report.md").write_text(
        f"# Experiment analysis\n\n{LABEL}\n\nObserved simulated lift was "
        f"{result['absolute_lift'] * 100:.2f} percentage points, with two-sided "
        f"p={result['p_value_two_sided']:.3f}. Estimated power under the specified "
        f"simulation was {result['simulated_power']:.1%}.\n\n"
        "Assess practical significance against a prespecified business threshold. "
        "The fixed-horizon test assumes independent units and no repeated peeking.\n", encoding="utf-8")
    print(pd.Series(result).to_string())


if __name__ == "__main__":
    main()
