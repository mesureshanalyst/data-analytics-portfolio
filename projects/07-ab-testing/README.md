# 07 | A/B Testing & Experiment Analysis

**Python implementation** [`src/experimentation/`](../../src/experimentation/)

**Synthetic educational experiment — no real product outcomes.**

## Question and method

How should a team plan and interpret a fixed-horizon conversion experiment?
The simulation generates independent Bernoulli outcomes from specified rates.
It uses a two-sided pooled z-test, Wilson intervals for individual rates and
a Newcombe score interval for the difference. The effect is reported in
absolute percentage points and relative lift where the control rate is nonzero.

The sample-size approximation assumes a fixed horizon, independent units and
specified alpha, power and allocation ratio. The planning table varies baseline,
minimum detectable effect and allocation. Monte Carlo simulations estimate
rejection frequency under the assumed effect and under the null.
The sample-ratio diagnostic compares observed assignment counts with the
planned allocation using a Pearson chi-square statistic. Small expected counts
need a more suitable exact method.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m experimentation.ab_test --baseline 0.10 --variant 0.112 --users-per-group 10000 --seed 42
.\.venv\Scripts\python.exe -m pytest -q tests/test_experimentation.py
```

Outputs include simulated results, planning sensitivity, a chart and an
executive report under the ignored project `outputs/` directory.

## Interpretation

Statistical significance does not establish commercial significance. Set a
minimum worthwhile effect and guardrail metrics before the experiment.
Check assignment integrity and exposure logging. Repeated peeking and multiple
comparisons can inflate false positives. This implementation does not provide
a sequential testing correction.

## Interview practice

Why does a smaller detectable effect require more users? The sample-size
formula scales approximately with the inverse squared effect. Why check sample
ratios? Unexpected assignment imbalance can indicate problems with allocation
or measurement that undermine interpretation.
