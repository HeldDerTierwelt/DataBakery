# Card 13: Ensemble of linear model and boosting

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
If the linear model and the boosted model make different errors, a weighted average cancels part of them.

## Change
Prediction = w × (linear model of card 10) + (1 − w) × (model of card 12), w from {0.25, 0.5, 0.75}, chosen on validation.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.
Compared with the better of cards 10 and 12.

## Checks
Must stay green: all previous.

## Blocked by
Card 12.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
