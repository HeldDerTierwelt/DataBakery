# Card 7: Kiel Week (H2) — Zhouling Zhang

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

**Notebook:** [07_kiel_week.ipynb](../3_Model/07_kiel_week.ipynb)

> Historical combined experiment. For the separate Week 6 run starting from Card 02, see [W6-07](W6-Zhouling-kiel-week.md).

## Hypothesis
Revenue is higher during Kiel Week (rolls on average €539 instead of €399, not yet adjusted for weekday and season).

## Change
Add only the calendar flag `KielerWoche` to Card 4. Keep its holiday features and all other settings unchanged. Compare the paired forecasts on identical rows, and report Card 1 as the original benchmark.

## Decision rule
**Segment rule (set before running):** adopt if Kiel Week MAPE falls by at least 5 percentage points compared with Card 4, and overall validation MAPE gets worse by at most 0.2 points.
Segment: the 9 Kiel Week days in the validation year (2018). Only one Kiel Week, so treat the result as a hint.

## Checks
Must stay green: all previous, incl. K4. Adds: the 2019 Kiel Week days are flagged in the test rows.

## Blocked by
Card 4 (this individual assignment compares with the best existing linear model, rather than the common Card 3 starting point).

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.

## Result

The candidate reduced Kiel Week MAPE from 23.21% to 19.78% (−3.43 percentage points). Overall MAPE went from 18.26% to 18.19% (−0.06 points using unrounded values). The overall guardrail passed, but the event improvement missed the 5-point threshold. Zhouling selected Card 7 as the current best after review, as an exception to the original rule. See the [experiment log](../experiments/LOG.md) and [decision log](../DECISIONS.md).
