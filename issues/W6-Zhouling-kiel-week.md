# W6-07: Zhouling-kiel-week

Add only the published Kiel Week flag to Card 02. Only one event falls in validation.

Start with Card 02: per-group weekday, month and straight trend, euro target before changes. Compare on identical validation rows (August 2017–July 2018) with Card 01, Card 02 and the incumbent combined Card 07. Apply the existing segment rule: Kiel Week MAPE at least 5 points lower and overall at most 0.2 points worse than combined 07.

**Checks:** training-only fit, fitted feature list, paired validation keys, reference scores and submission IDs. [Notebook](../3_Model/Zhouling-kiel-week.ipynb) · [Metrics](../3_Model/output/week6/Zhouling-kiel-week-metrics.csv) · [Local submission](../3_Model/output/week6/Zhouling-kiel-week-submission.csv)

**Forecast:** reject by rule. **Finding recommendation:** accept as a validation observation; team sign-off pending. Kiel Week MAPE fell from 25.62% to 20.03% versus 02 but was 0.25 points worse than combined 07 (nine days in one event). See [log](../experiments/LOG.md).
