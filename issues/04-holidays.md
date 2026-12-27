# Card 4: Holiday day type × group (H3)

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

> Historical combined experiment. For the separate Week 6 run starting from Card 02, see [W6-04](W6-Alexander-holidays.md).

## Hypothesis
Open public holidays move revenue strongly and differently per group (rolls +78 %, confectionery +98 %, cakes +33 %, bread −41 %; New Year's Eve cakes about 7×). A model with only weekday and month misses this.

## Change
Add the holiday day types (open public holiday, Easter/Whit Sunday, Christmas Eve, New Year's Eve) as columns in each group's model; equivalent to the 22 interaction columns of DECISIONS 2026-11-27. Code exists: `src/bakery_holidays.py`.

## Decision rule
**Segment rule:** adopt if MAPE on the named segment falls by at least 5 percentage points compared with the current best, and overall validation MAPE gets worse by at most 0.2 points.
Segment: the 7 validation dates with a holiday day type (3 / 2 / 1 / 1). Single cases, so report the result as a hint.

## Checks
Must stay green: all previous, incl. K14–K16. Adds: the test-year rows get the correct day types (K26). *Corrected 2026-12-10:* Reformation Day 2018-10-31 and 1 May 2019 are not in the Kaggle test file (shop closed), so they are not checked; K26 checks the 8 holiday-type dates that are in the file and that Good Friday is absent.

## Blocked by
Card 3.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
