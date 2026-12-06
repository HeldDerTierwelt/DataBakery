# Card 10: Combine adopted changes

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Cards 4–9 were each tested against card 3. Together, the adopted changes add up, but some may overlap (e.g. school holidays and smooth season).

## Change
One linear model per group with every change adopted in cards 4–9.

## Decision rule
Adopt if overall validation MAPE is not worse than the best single card. Otherwise remove the adopted changes one at a time (smallest single gain first) until it is.

## Checks
Must stay green: all previous. The final feature list is recorded (K11).

## Blocked by
Cards 4, 5, 6, 7, 8, 9 (only those not rejected need to be included; all must be finished).

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
