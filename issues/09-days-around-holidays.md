# Card 9: Days around holidays — Alexander Goy

**Labels:** experiment · **Stage:** `3_Model` · **Status:** run; adopted by the segment rule; extended by Card 9b (current best)

**Notebook:** [09_days_around_holidays.ipynb](../3_Model/09_days_around_holidays.ipynb)

## Hypothesis
People shop ahead before a day on which the bakery is closed (bread peak before Easter) and catch up on the first day after it. Bridge days are outing days.

## Change
Add three yes/no columns to combined 07, built from the calendar only (DECISIONS 2026-12-28, Card 9):
- `before_closed_holiday`: day before a usually closed public holiday (Holy Thursday, 30 April),
- `after_closed_holiday`: first day after one (27 December, 2 January, Holy Saturday, 2 May),
- `bridge_day`: Monday before a Tuesday public holiday, Friday after a Thursday public holiday.

"Usually closed" is a fixed list from the training years: Christmas Day, Second Day of Christmas, New Year's Day, Good Friday, Labor Day. Unplanned closures (e.g. the 3-day closure before 2014-05-05) are **not** used: they are not known in advance. Days with a holiday day type from Card 4 (Christmas Eve, New Year's Eve) stay 0.

## Decision rule
**Segment rule (changed from standard before running):** adopt if MAPE on the days with any of the three flags falls by at least 5 percentage points compared with combined 07, and overall MAPE gets worse by at most 0.2 points. Card 1 is reported alongside.

## Checks
Must stay green: all previous. Adds **K27** ([checks/test_days_around.py](../checks/test_days_around.py)): the closed-holiday list matches the training data; fixed calendar examples flagged correctly and their neighbours not; validation counts 2 / 4 / 4 counted by hand; days with a holiday day type stay 0; columns depend on the date only. Plus K11, K9, K10d and K17/K25 for the model and its Kaggle file.

## Blocked by
Card 7 (best model at the time).

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.

## Result

Flagged days (9 dates, 47 rows): MAPE 29.98 % → 24.13 % (−5.85 points). Overall: 18.19 % → **17.97 %** (−0.22 points); Card 1: 22.04 %. Rolls −0.52, Cakes −0.25, Bread −0.06 points. Most of the gain comes from the first day after a closed holiday (29.70 → 21.49 %). **Forecast: adopt; Card 9 is the new best model.** Finding: recommend accept, pending team review; only 9 validation dates. See the [experiment log](../experiments/LOG.md).
