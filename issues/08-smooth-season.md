# Card 8: Smooth seasonality instead of month

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
The month jumps at month boundaries (30 Nov → 1 Dec) although demand changes gradually. Smooth curves over the year (sine and cosine of the day of the year, 2–3 frequencies) fit the season better, including the run-up to Christmas.

## Change
Replace the month one-hot columns with sine/cosine terms of the day of the year.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.

## Checks
Must stay green: all previous. Adds: the season columns depend on the date only and are identical for the same day of the year in different years.

## Blocked by
Card 3.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
