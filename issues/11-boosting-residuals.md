# Card 11: Gradient boosting on the residuals of the linear model

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Trees find combinations such as "warm *and* Saturday *and* school holiday" that a linear model misses. Trees cannot extend the time trend into the test year, so they learn only what the linear model of card 10 leaves over.

## Change
Fit scikit-learn `HistGradientBoostingRegressor` on the residuals (in log space) of the card-10 model, with the same features and default settings. Prediction = linear model + boosting correction.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.
Compared with card 10.

## Checks
Must stay green: all previous, incl. K9 and K22 (the test-year level must not run away). Adds: fixed random seed; the boosting is fitted on training rows only.

## Blocked by
Card 10.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
