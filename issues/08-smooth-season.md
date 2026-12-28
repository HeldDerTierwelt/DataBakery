# Card 8: Smooth season instead of month — Alexander Goy

**Labels:** experiment · **Stage:** `3_Model` · **Status:** run; not adopted under the standard rule (−0.488 points, needed −0.5)

**Notebook:** [08_smooth_season.ipynb](../3_Model/08_smooth_season.ipynb)

## Hypothesis
The month jumps at month boundaries (30 Nov → 1 Dec) although demand changes gradually. Smooth curves over the year (sine and cosine of the day of the year, 2–3 frequencies) fit the season better, including the run-up to Christmas.

## Change
In Card 9b (current best), replace the 11 month columns with 6 columns: sine and cosine of the position in the year for **3 frequencies** (fixed before running, DECISIONS 2026-12-28). The position uses a fixed non-leap calendar (29 February = 28 February).

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with Card 9b, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point.

## Checks
Must stay green: all previous. Adds **K28** ([checks/test_smooth_season.py](../checks/test_smooth_season.py)): the season columns depend on the date only and are identical for the same calendar day in different years; fixed values by hand; month columns replaced in place, nothing else changed. Plus K9, K10d, K17/K25.

## Blocked by
Card 9b (current best).

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.

## Result

Overall MAPE 17.79 % → 17.30 % (−0.488 points, needed −0.5); Card 1: 22.04 %. Seasonal bread 47.5 → 37.1 %, Confectionery 23.2 → 21.8 %; Rolls, Croissants and Cakes slightly worse (+0.17 to +0.25). **Forecast: reject by the rule set before running; keep Card 9b.** Finding: recommend accept, pending team review. See the [experiment log](../experiments/LOG.md).
