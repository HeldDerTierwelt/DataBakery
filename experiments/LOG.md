# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

<!--
## YYYY-MM-DD: <card id> <short title>
**Change vs. previous best:** <one line>
**Data / features:** <version or commit>
**Config / seed(s):** <...>
**Validation result:** <metric overall> (baseline: <metric>)
**By segment:** <metric per relevant group>
**Checks:** all passing / <which failed>
**Verdict:** adopted / rejected / inconclusive, with reason
**Commit:** <sha>
-->

## 2026-12-06: Card 1 End-to-end baseline (mean per group × weekday × month)
**Change vs. previous best:** first entry; sets the reference.
**Data / features:** course files `umsatzdaten_gekuerzt.csv`, `wetter.csv`, `kiwo.csv`; baseline = mean `Umsatz` per group × weekday × month over training 2013-07-01 – 2017-07-31 (fallback group × month, then group; not needed on any validation row). Code: `src/bakery_baseline.py`, notebook `2_BaselineModel/01_baseline.ipynb`.
**Config / seed(s):** none (deterministic).
**Validation result:** MAPE **22.04 %**, MAE 37.4 € on 1,841 rows / 357 dates (MAPE = mean over rows, every row weighted equally, as on Kaggle).
**By segment:** Bread 19.9 % · Rolls 18.9 % · Croissants 21.0 % · Confectionery 25.7 % · Cakes 19.7 % · Seasonal bread 54.3 % (56 rows) | Mon 21.5 · Tue 22.8 · Wed 22.7 · Thu 23.5 · Fri 18.4 · Sat 21.6 · Sun 23.6 | December/holiday 30.7 % (195 rows) vs. other 21.0 % | Kiel Week 19.3 % (45 rows, one Kiel Week) | summer (Apr–Sep) 19.8 % vs. winter 24.2 %.
**Notes:** mean baseline is above actual for Rolls (408 vs. 369 €) and Cakes (281 vs. 260 €): the baseline averages over years with a higher revenue level. Largest single errors: small seasonal-bread days in November and confectionery on holidays.
**Checks:** K1–K6, K6b, K8, K10, K10b, K10c, K12, K13–K18 passing (58 tests incl. can-fail tests). K17 and K18 went red first (no submission code), then green.
**Kaggle submission:** `2_BaselineModel/output/baseline_submission.csv`, same rule fitted on all sales up to 2018-07-31; 1,830 test rows (2018-08-01 – 2019-07-30), all from group × weekday × month, no fallback. Test file ids have 7 digits (YYMMDD + group), not 9 as in the sample submission. Kaggle score (reported by the team 2026-12-10): **19.512 %** MAPE.
**Verdict:** reference set. Every later card is compared with 22.04 %.
**Commit:** the commit "Card 1: end-to-end baseline" (sha in `git log`).

## 2026-12-08: Card 2 Linear regression per group (weekday, month, time trend)
**Change vs. previous best:** rule → model: one ordinary least-squares regression per product group instead of the mean per group × weekday × month.
**Data / features:** same prepared data as card 1. Features (K11): `weekday_Tuesday` … `weekday_Sunday` (Monday = reference), `month_2` … `month_12` (January = reference), `trend` = years since 2013-07-01. Target `Umsatz` in €. Code: `src/bakery_linear.py`, notebook `3_Model/02_linear_regression.ipynb` (moved from `2_BaselineModel/` on 2026-12-10).
**Config / seed(s):** scikit-learn `LinearRegression`, defaults; deterministic.
**Validation result:** MAPE **19.88 %** (baseline 22.04 %, −2.17 points), MAE 34.5 € (baseline 37.4 €). Paired week-bootstrap of the difference: 90 % interval −3.5 to −0.9 points.
**By segment (linear vs. baseline):** Bread 19.96 vs. 19.91 · Rolls 12.33 vs. 18.87 · Croissants 20.88 vs. 21.03 · Confectionery 24.75 vs. 25.66 · Cakes 15.12 vs. 19.68 · Seasonal bread 60.31 vs. 54.31 | Mon 19.0 · Tue 21.3 · Wed 20.1 · Thu 20.2 · Fri 17.2 · Sat 18.4 · Sun 22.9 (all better) | December/holiday 25.2 vs. 30.7 | Kiel Week 25.6 vs. 19.4 (worse; 45 rows, one Kiel Week) | summer 18.4 vs. 19.8 · winter 21.3 vs. 24.2.
**H1 side run (no weekday columns):** MAPE 22.60 % (+2.7 points vs. with weekday; Sunday 32.4 % vs. 22.9 %). Weekend coefficients vs. Monday (€, training): Saturday positive for all groups (+3 to +114); Sunday positive for Rolls, Croissants, Confectionery, Cakes, but **negative for Bread (−59)** and about 0 for Seasonal bread. So "all groups sell more on weekends" does not hold for Bread on Sundays.
**Notes:** the model is now **too low** on average (Rolls 344 vs. actual 369 €, Cakes 241 vs. 260 €), where the baseline was too high. Yearly means show why: revenue fell until 2015/16 and was flat or slightly rising after, but the straight trend keeps falling (Rolls −25 €/year). In the Kaggle year the gap grows (Rolls forecast mean 339 € vs. 369 € in the last labelled year, −8 %; within the K22 limit of ±20 %). Kiel Week (June, end of the validation year) likely suffers most from this.
**Checks:** all 70 passing, incl. new K9, K11, K22 and K10c, K12, K17, K18 on the model output; each new check has a can-fail test. K9, K11, K22 went red first (module missing), then green.
**Kaggle submission:** `3_Model/output/card_02/linear_submission.csv`, fitted on all sales up to 2018-07-31. Kaggle score (reported by the team 2026-12-10): **23.153 %** MAPE, worse than the baseline (19.512 %) although better on validation. Mean forecast is below the 2017/18 actuals for Bread −6 %, Rolls −8 %, Croissants −9 %, Cakes −8 % (falling trend extrapolated); baseline −2 to +9 %.
**Verdict:** **adopted** by the standard rule (overall −2.17 ≥ 0.5 points; Bread +0.04, Rolls −6.54, Cakes −4.56, none worse by more than 1 point). Not yet "good enough" (block 4): overall 19.88 % vs. the required ≤ 19.84 % (10 % below 22.04), and Bread is not lower than the baseline.
**Commit:** the commit "Card 2: linear regression per product group" (sha in `git log`).
