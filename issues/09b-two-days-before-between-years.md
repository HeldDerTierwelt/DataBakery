# Card 9b: Two days before closed holidays and "between the years" — Alexander Goy

**Labels:** experiment · **Stage:** `3_Model` · **Status:** run; rule missed (−3.29 points, needed −5), adopted as an exception 2026-12-28, current best model

**Notebook:** [09b_two_days_before_between_years.ipynb](../3_Model/09b_two_days_before_between_years.ipynb)

## Hypothesis
People shop ahead not only one but two days before a closed holiday, and demand stays high in the days between Christmas and New Year.

## Change
Add two yes/no columns to Card 9 (current best), calendar only (DECISIONS 2026-12-28, Card 9b):
- `two_days_before_closed_holiday`: two days before a usually closed public holiday, if neither that day nor the next is closed (Wednesday before Good Friday, 29 April, 23 and 30 December),
- `between_years`: 27–30 December.

Chosen from a look at the training years only (revenue vs. the same weekday within ±4 weeks): two days before was clearly raised (Bread +48 %), three days before only slightly; after a closed holiday, revenue stayed high only after Christmas. Window sizes were not tried out on the validation year.

## Decision rule
**Segment rule:** adopt if MAPE on the days with either new flag falls by at least 5 percentage points compared with Card 9, and overall MAPE gets worse by at most 0.2 points. Card 1 is reported alongside.

## Checks
Must stay green: all previous. Adds to [checks/test_days_around.py](../checks/test_days_around.py): fixed examples, validation counts 4 / 4 by hand, Card 9 columns unchanged by the extension, date only, K11, K9, K10d, K17/K25.

## Blocked by
Card 9.

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.

## Result

Newly flagged days (7 dates, 37 rows): MAPE 23.13 % → 19.83 % (−3.29 points, needed −5). Overall 17.97 % → 17.79 % (−0.18 points); Bread, Rolls and Cakes each slightly better. "Between the years" alone: 24.29 → 17.85 % (4 dates). **Forecast: reject by the rule set before running; keep Card 9.** Adopting it anyway would be an exception after seeing the results (as with Card 7) and is left to the team. Finding: recommend accept, pending team review. See the [experiment log](../experiments/LOG.md).

**Update 2026-12-28:** adopted as an exception by HeldDerTierwelt, to be confirmed by the team (DECISIONS 2026-12-28). Had the columns been part of Card 9, the combined change would have passed the segment rule against combined 07 (−5.10 points on 15 dates); this comparison was chosen after seeing the result.
