# Card 7: Kiel Week (H2)

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Revenue is higher during Kiel Week (rolls on average €539 instead of €399, not yet adjusted for weekday and season).

## Change
Add `KielerWoche` as a column in each group's model.

## Decision rule
**Segment rule:** adopt if MAPE on the named segment falls by at least 5 percentage points compared with the current best, and overall validation MAPE gets worse by at most 0.2 points.
Segment: the 9 Kiel Week days in the validation year (2018). Only one Kiel Week, so treat the result as a hint.

## Checks
Must stay green: all previous, incl. K4. Adds: the 2019 Kiel Week days are flagged in the test rows.

## Blocked by
Card 3.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
