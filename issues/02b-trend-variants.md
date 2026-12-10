# Card 2b: Trend variants — with trend, without trend, level column from 2015/16

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
Revenue did not fall steadily: it stepped down in 2015/16 and stayed flat after. A straight trend keeps falling and forecasts too low (card 2 was 6–9 % below the 2017/18 level for Bread, Rolls, Croissants and Cakes in the Kaggle year; Kaggle 23.153 % vs. baseline 19.512 %). Without a trend, or with a one-off level step, the forecast should stay at a realistic level.

## Change
Same model as card 2 (one linear regression per group, weekday and month as yes/no columns), with three forms of the level:
- `linear`: years since 2013-07-01 (card 2),
- `none`: no trend column,
- `step_2015`: yes/no column `level_2015` = 1 from 2015-07-01.

Reported next to the baseline (card 1).

## Decision rule
"Without trend" is the default. `linear` or `step_2015` is adopted only if it beats "without trend" by the **standard rule** (overall validation MAPE at least 0.5 points lower, none of Bread, Rolls, Cakes more than 1 point worse). Kaggle scores are not used for the choice (DECISIONS 2026-12-10). The `level_2015` date was chosen after looking at the data, so a small advantage is not enough.

## Checks
Must stay green: all from cards 1 and 2.
Adds: K11 for each variant (exact feature list), **K23**: `level_2015` is 0 before 2015-07-01 and 1 from that date, built from the date only.
K22 (test-year level within ±20 %) for every variant.

## Blocked by
Card 2.

Evaluation on the validation year 2017-08-01 – 2018-07-31 only; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.
