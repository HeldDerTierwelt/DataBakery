# W6-03: Alexander-log-target

Change only the target to log revenue, then convert predictions back to euros. This is a modelling variant, not a Week 4 feature.

Start with Card 02: per-group weekday, month and straight trend, euro target before changes. Compare on identical validation rows (August 2017–July 2018) with Card 01, Card 02 and the incumbent combined Card 07. Apply the existing standard rule: overall MAPE at least 0.5 points lower and Bread, Rolls and Cakes each at most 1 point worse than combined 07.

**Checks:** training-only fit, fitted feature list, paired validation keys, reference scores and submission IDs. [Notebook](../3_Model/Alexander-log-target.ipynb) · [Metrics](../3_Model/output/week6/Alexander-log-target-metrics.csv) · [Local submission](../3_Model/output/week6/Alexander-log-target-submission.csv)

**Forecast:** reject by rule. **Finding recommendation:** accept as a validation observation; team sign-off pending. Overall error fell versus 02, but Bread worsened by 0.47 points. The log target is not a calendar feature. See [log](../experiments/LOG.md).
