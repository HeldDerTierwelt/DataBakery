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
**Kaggle submission:** `2_BaselineModel/output/baseline_submission.csv`, same rule fitted on all sales up to 2018-07-31; 1,830 test rows (2018-08-01 – 2019-07-30), all from group × weekday × month, no fallback. Test file ids have 7 digits (YYMMDD + group), not 9 as in the sample submission. Kaggle score: not yet submitted.
**Verdict:** reference set. Every later card is compared with 22.04 %.
**Commit:** the commit "Card 1: end-to-end baseline" (sha in `git log`).
