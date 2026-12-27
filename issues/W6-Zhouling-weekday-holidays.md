# W6-04b: Zhouling-weekday-holidays

Combined extension: add holiday types and weekday interactions to Card 02. Compare with holiday_only to isolate the interactions. Only one validation date activates them.

Start with Card 02: per-group weekday, month and straight trend, euro target before changes. Compare on identical validation rows (August 2017–July 2018) with Card 01, Card 02 and the incumbent combined Card 07. Apply the existing standard rule: overall MAPE at least 0.5 points lower and Bread, Rolls and Cakes each at most 1 point worse than combined 07.

**Checks:** training-only fit, fitted feature list, paired validation keys, reference scores and submission IDs. [Notebook](../3_Model/Zhouling-weekday-holidays.ipynb) · [Metrics](../3_Model/output/week6/Zhouling-weekday-holidays-metrics.csv) · [Local submission](../3_Model/output/week6/Zhouling-weekday-holidays-submission.csv)

**Forecast:** reject by rule. **Finding recommendation:** drop as a forecast improvement; team sign-off pending. Interactions raised overall error by 0.06 points versus holidays alone. Sparse coverage prevents a general conclusion. See [log](../experiments/LOG.md).
