# W6-04: Alexander-holidays

Add holiday types to Card 02. Each product group learns its own euro adjustment.

Start with Card 02: per-group weekday, month and straight trend, euro target before changes. Compare on identical validation rows (August 2017–July 2018) with Card 01, Card 02 and the incumbent combined Card 07. Apply the existing segment rule: holiday MAPE at least 5 points lower and overall at most 0.2 points worse than combined 07.

**Checks:** training-only fit, fitted feature list, paired validation keys, reference scores and submission IDs. [Notebook](../3_Model/Alexander-holidays.ipynb) · [Metrics](../3_Model/output/week6/Alexander-holidays-metrics.csv) · [Local submission](../3_Model/output/week6/Alexander-holidays-submission.csv)

**Forecast:** reject by rule. **Finding recommendation:** accept as a validation observation; team sign-off pending. Holiday MAPE fell from 46.09% to 26.21% versus 02, but only 1.07 points versus combined 07 (seven dates). See [log](../experiments/LOG.md).
