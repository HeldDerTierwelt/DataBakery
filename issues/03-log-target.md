# Card 3: Log target

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

> Historical combined experiment. For the separate Week 6 run starting from Card 02, see [W6-03](W6-Alexander-log-target.md).

## Hypothesis
MAPE scores relative errors, and groups differ about 6× in size. On log(`Umsatz`) the effects become percentages ("Saturday +25 %") instead of fixed € amounts, which fits a bakery better and should lower MAPE.

## Change
Train on log(`Umsatz`) and transform predictions back with exp. Same features as card 2b: weekday, month and `level_2015` (no straight trend; DECISIONS 2026-12-10). On the log scale the `level_2015` step becomes a percentage.

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with the current best, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.

## Checks
Must stay green: all previous. Adds: predictions back on the € scale (no log values in the output), all finite and > 0.

## Blocked by
Card 2b.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
