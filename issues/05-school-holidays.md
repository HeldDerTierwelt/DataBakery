# Card 5: School holidays Schleswig-Holstein

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Kiel draws tourists in summer, and families are off during school holidays. This shifts demand beyond what the month explains, especially for rolls and croissants. The data does not contain this information yet.

## Change
Add a yes/no column "school holiday SH" (optionally one per holiday type: summer, autumn, Christmas, Easter). New data source: official SH school holiday dates 2013–2019; add it to AGENTS.md under "Additional data sources".

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.

## Checks
Must stay green: all previous. Adds **K21**: school holiday dates 2013-07 – 2019-07 complete (every year has summer, autumn, Christmas and Easter holidays), compared with the official list for at least two years; the feature depends on the date only.

## Blocked by
Card 3.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
