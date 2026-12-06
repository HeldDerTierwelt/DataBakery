# Card 1: End-to-end baseline (course baseline)

**Labels:** experiment, ready-for-agent · **Stage:** `2_BaselineModel`

## Hypothesis
A lag-free average per product group × weekday × month is the simplest forecast that works for the validation year *and* the Kaggle test year (course week 5: "a lag-free baseline (average per product group, weekday and month), evaluated on your validation year, plus a prediction file in the Kaggle format"). Every later card has to beat it.

## Change
None (first card). Builds the full pipeline:
raw data → prepared data (K1–K6, K6b, K8) → baseline = mean `Umsatz` per group × weekday × month over the training period → validation MAPE (main) and MAE in €, overall, per group and per segment (weekday Mon→Sun, December/holidays, Kiel Week, summer/winter) → saved prediction table → Kaggle file (`id,umsatz`) from the same rule computed on all data up to 2018-07-31.
Fallback for a cell without training rows: group × month mean, then group mean (recorded in DECISIONS 2026-12-06).

## Decision rule
Nothing to adopt. Done when all checks pass and the baseline MAPE (overall and per group) is logged in `experiments/LOG.md`.

## Checks
Must stay green: K1–K6, K13–K16.
Adds: K6b, K8, K10 (baseline covers every evaluated row; fitted on training only; MAPE matches LOG), K10b (for fixed rows the baseline equals the training mean of that group × weekday × month, computed independently from the raw file; one row exercises each fallback branch), K10c, K12, K17, K18.

## Blocked by
None (can start immediately).
