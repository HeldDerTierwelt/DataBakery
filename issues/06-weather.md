# Card 6: Weather

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Warm days sell more cakes and rolls, rainy days less. Weather adds accuracy beyond the season.

## Change
Add `Temperatur`, weather-code classes, `Bewoelkung` and `Wetter_fehlt`. The team fixes the weather-code class scheme at the start of the card and records it in DECISIONS (missing code = own class "no notable weather").
Observed weather stands in for the forecast, so report the gain as an **upper bound**.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.

## Checks
Must stay green: all previous, incl. K5. Adds: every weather code maps to exactly one class; test-year weather gaps filled with the training monthly mean (same rule as K5).

## Blocked by
Card 3.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
