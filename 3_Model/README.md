# Model Definition and Evaluation

Every model after the baseline (card 1) lives here. Results and verdicts: [experiments/LOG.md](../experiments/LOG.md).

| Card | Notebook | Validation MAPE | Outputs |
|---|---|---|---|
| 2 Linear regression per group (weekday, month, trend) | [02_linear_regression.ipynb](02_linear_regression.ipynb) | 19.88 % (baseline 22.04 %) | `output/card_02/linear_*.csv` |
| 2b Trend variants: with trend / without / `level_2015` | [02b_trend_variants.ipynb](02b_trend_variants.ipynb) | 19.88 % / 22.07 % / 19.67 % | `output/card_02b/trend_*.csv` |
| 3 Log target (weekday, month, `level_2015`) | [03_log_target.ipynb](03_log_target.ipynb) | 18.73 % (card 2b 19.67 %) | `output/card_03/log_target_*.csv` |
| 4 Holiday day types (card 3 + 4 holiday columns) | [04_holidays.ipynb](04_holidays.ipynb) | 18.26 % (card 3 18.73 %) | `output/card_04/holidays_*.csv` |
