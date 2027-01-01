# Synthetic experiment dictionary

All data is simulated for education. No values describe a real experiment.

| Field | Meaning |
| --- | --- |
| control_rate, variant_rate | Simulated conversion fractions |
| control_conversions, variant_conversions | Binomial success counts |
| users_per_group | Assigned units in each group |
| absolute_lift | Variant minus control, in proportion units |
| relative_lift | Relative change, undefined when control is zero |
| difference_ci_low, difference_ci_high | Newcombe score interval for the difference |
| p_value_two_sided | Pooled two-proportion test p-value |
| simulated_power, simulated_type_i | Rejection frequencies under specified alternative and null |
| control_n, variant_n | Approximate planned sample sizes |

The planning ratio is variant size divided by control size. Percentage-point
lift is the absolute lift multiplied by 100.
