# Card 14: Forecast range (question A)

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
A range from the training errors per group gives the manager a usable "expect between … and …".

## Change
Add an 80 % range to each prediction of the best model: 10 % and 90 % quantiles of the training residuals per group (relative, in log space). Fitted on training only.

## Decision rule
Adopt if 75–85 % of validation rows fall inside the range, overall and in each group. Otherwise widen it per group, or report the range as unreliable for that group.

## Checks
Must stay green: all previous. Adds K19 (lower ≤ point ≤ upper, all finite; range fitted on training only; method and coverage recorded before the final run).

## Blocked by
Card 13.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
