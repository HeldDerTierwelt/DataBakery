# Card 2: Linear regression per group — weekday, month, time trend

**Labels:** experiment, ready-for-agent · **Stage:** `2_BaselineModel`

## Hypothesis
The baseline averages 2013–2017, but revenue fell about 17 % from 2014 to 2016, so its level is too high. A time trend corrects the level. One model per group keeps each group's own weekday and season pattern, as the baseline does.

## Change
Rule → model: one linear regression per product group with weekday (one-hot), month (one-hot) and a linear time trend. Raw `Umsatz` as target (log comes in card 3).
Side run for H1: the same model without weekday columns, reported next to it.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.
Compared with card 1. Also report whether "good enough" (canvas block 4: overall MAPE ≥ 10 % lower than the baseline, and lower in groups 1, 2, 5) is already met.

## Checks
Must stay green: all from card 1.
Adds: K9 (all learned steps fitted on training only), K11 (`id` and `Umsatz` not among the inputs; feature list recorded), new **K22**: the predicted mean daily revenue per group in the test year lies within ±20 % of the last training year's mean (catches a trend that runs away when extended into the future).

## Blocked by
Card 1.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
