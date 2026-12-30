# 07 | A/B Testing & Experiment Analysis

## Objective

Demonstrate a repeatable experiment-analysis workflow: define a metric and hypotheses, plan sample size, estimate conversion rates and confidence intervals, run a two-proportion test, and distinguish statistical from practical significance.

## Data

All observations are generated synthetically with a fixed seed. This case study is a methods demonstration, not evidence about a real product, customer population or company.

## Run

```bash
python -m experimentation.ab_test --baseline 0.10 --variant 0.112 --users-per-group 10000
```

## Method

The script uses independent Bernoulli outcomes, a two-sided two-proportion z-test, Wilson confidence intervals and an approximate two-sided sample-size calculation for a target minimum detectable effect. The assumed baseline rate, variant rate and sample sizes are inputs, not measured company outcomes.

## Discussion

Explain random assignment, the unit of randomisation, exposure logging, sample-ratio mismatch, guardrail metrics, multiple testing, peeking, confidence intervals, power and the difference between statistical and commercial significance.
