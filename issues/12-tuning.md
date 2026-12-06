# Card 12: Tune the boosting

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Default settings are rarely best. A small grid finds better settings without overfitting the validation year.

## Change
Small grid fixed before the run: learning rate {0.03, 0.1}, max depth {3, 5, none}, max iterations {200, 500}, min samples per leaf {20, 50}. Fit on training, select on validation. Log every combination.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.
Compared with card 11. If the best setting wins by less than 0.5 points, keep the defaults.

## Checks
Must stay green: all previous, incl. K9. The grid is written down in the card before the first run.

## Blocked by
Card 11.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
