# Card 9: Days around holidays and closures

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
People shop ahead before a holiday (bread peak before Easter) and catch up after a closure (peak on 2014-05-05 after a 3-day closure). Bridge days are outing days.

## Change
Add three yes/no columns: day before a public holiday or closed day, first opening day after a closure, bridge day.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.

## Checks
Must stay green: all previous. Adds: the columns are built from the calendar and the known closed-day list only (shuffling `Umsatz` leaves them identical); fixed examples (2014-05-05 = day after closure) are flagged correctly.

## Blocked by
Card 4.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
