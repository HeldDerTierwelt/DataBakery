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
**Verdict:** Forecast: adopt / reject, with reason. Finding: accepted / redo / drop, with reason.
**Commit:** <sha>
-->

## 2026-12-28: Card 8 Smooth season instead of month (Alexander)
**Change vs. previous best:** Card 9b with the 11 month columns replaced by 6 smooth season columns (sine and cosine of the position in the year, 3 frequencies, fixed before running; DECISIONS 2026-12-28, Card 8). Everything else unchanged.
**Data / features:** calendar only; position in the year on a fixed non-leap calendar. Code: `season="fourier3"` in `src/bakery_linear.py`; notebook [3_Model/08_smooth_season.ipynb](../3_Model/08_smooth_season.ipynb).
**Config / seed(s):** none (deterministic linear fits through July 2017).
**Validation result:** MAPE **17.300 %** vs. Card 9b 17.788 % (**−0.488 points**), combined 07 18.193 %, Card 1 22.042 %. MAE €30.13 vs. €30.54 (9b).
**By group (MAPE, 9b → 8):** Bread 17.79 → 17.65 · Rolls 12.19 → 12.43 · Croissants 18.06 → 18.32 · Confectionery 23.16 → 21.76 · Cakes 13.07 → 13.24 · **Seasonal bread 47.53 → 37.13** (56 rows). About two thirds of the overall gain comes from seasonal bread (−10.4 points on 3 % of rows); Rolls, Croissants and Cakes got slightly worse.
**By month (9b → 8):** largest gains Feb −3.97, Aug −2.43, Nov −2.81 points; largest losses Sep +2.98, Jun +0.92, Oct +0.83. Winter −1.04, summer +0.08.
**Season shape:** the smooth curve follows the summer peak and the November/December rise of seasonal bread more gradually than the month steps; for seasonal bread it predicts near zero outside its selling season, where there are no rows.
**Checks:** 181 passing: K28a (same calendar day same values, 29 Feb = 28 Feb, date only), K28b (fixed values by hand), K11 (month columns replaced by season columns in place, nothing else changed), K9, K10d, K17/K25. Before the run, K10d and K25 were red.
**Kaggle file:** `3_Model/output/card_08/smooth_season_submission.csv`, 1,830 rows; not uploaded.
**Verdict:** Forecast: **reject** by the standard rule set before running (−0.488 instead of ≤ −0.5 points overall; guardrail Bread/Rolls/Cakes passed). Keep Card 9b. Finding: recommend accept, pending team review: on this validation year the smooth curve helps seasonal bread and confectionery, but not the three large groups. Note for the team: the miss is 0.012 points; adopting it anyway would again be an exception after seeing the results.
**Commit:** the commit "Card 8: smooth season" (sha in `git log`).

## 2026-12-28: Card 9b Two days before closed holidays and "between the years" (Alexander)
**Change vs. previous best:** Card 9 plus two yes/no columns: `two_days_before_closed_holiday` and `between_years` (27–30 Dec). Chosen from a training-years-only analysis (DECISIONS 2026-12-28, Card 9b); window sizes were not tried on validation.
**Data / features:** calendar only. Code: `src/bakery_days_around.py` (`extended=True`), `days_around="extended"` in `src/bakery_linear.py`; notebook [3_Model/09b_two_days_before_between_years.ipynb](../3_Model/09b_two_days_before_between_years.ipynb). Flagged sales dates, training / validation: two days before 16 / 4, between the years 15 / 4; 7 validation dates in all (30.12.2017 has both), 37 rows.
**Config / seed(s):** none (deterministic linear fits through July 2017).
**Validation result:** MAPE **17.788 %** vs. Card 9 17.970 % (−0.182 points), combined 07 18.193 %, Card 1 22.042 %. MAE €30.53 vs. €30.91 (Card 9).
**Segment (rule):** newly flagged days 23.13 → **19.83 %** (**−3.29 points**, 37 rows); of these: between the years 24.29 → 17.85 (21 rows), two days before 24.02 → 22.23 (21 rows). Other days 17.87 → 17.75.
**By group (MAPE, 9 → 9b):** Bread 18.03 → 17.79 · Rolls 12.51 → 12.19 · Croissants 18.16 → 18.06 · Confectionery 23.13 → 23.16 · Cakes 13.40 → 13.07 · Seasonal bread 47.47 → 47.53. December/holiday segment 19.70 → 18.79.
**Learned effects (training):** two days before Bread +33 %, Rolls +28 %, Cakes +24 %; between the years Croissants +48 %, Rolls +36 %, Cakes +29 %, Bread +15 %.
**Checks:** 174 passing (K27b examples and validation counts 4 / 4 by hand, card 9 columns unchanged by the extension, K27c, K11, K9, K10d, K17/K25). Before the run, K10d and K25 were red.
**Kaggle file:** `3_Model/output/card_09b/two_days_before_between_years_submission.csv`, 1,830 rows; not uploaded.
**Verdict:** Forecast: **reject** by the segment rule set before running (−3.29 instead of ≤ −5 points on the flagged days); keep Card 9. Note for the team: every large group and the overall MAPE improved slightly (−0.18 points), and "between the years" alone improved by 6.4 points on 4 dates. Adopting it anyway would be an exception after seeing the results, as with Card 7; that is a team decision, not taken here. Finding: recommend accept, pending team review. 7 validation dates only.
**Update 2026-12-28 (after the verdict above):** adopted as an **exception** by HeldDerTierwelt (DECISIONS 2026-12-28), to be confirmed by the team. Reason: had the two columns been part of Card 9, the combined change would have passed the segment rule against combined 07 (all five columns' days, 15 dates / 78 rows: 27.73 → 22.63 %, −5.10 points; overall 18.193 → 17.788 %). That comparison was chosen after seeing the result and passes by 0.10 points. Card 9b is the new best model (17.79 %).
**Commit:** the commit "Card 9b: two days before closed holidays and between the years" (sha in `git log`).

## 2026-12-28: Card 9 Days around holidays (Alexander)
**Change vs. previous best:** combined 07 plus three yes/no columns per product-group model: `before_closed_holiday`, `after_closed_holiday`, `bridge_day` (DECISIONS 2026-12-28, Card 9). A column that never occurs in a group's training rows is left out (seasonal bread has no `before_closed_holiday`). Everything else unchanged.
**Data / features:** calendar only: `holidays` package (SH) plus a fixed list of usually closed holidays from the training years (Christmas Day, Second Day of Christmas, New Year's Day, Good Friday, Labor Day). No unplanned closures. Code: `src/bakery_days_around.py`, switch `days_around=True` in `src/bakery_linear.py`; notebook [3_Model/09_days_around_holidays.ipynb](../3_Model/09_days_around_holidays.ipynb). Flagged sales dates, training / validation: before 7 / 2, after 16 / 4, bridge 8 / 4; 9 validation dates in all (30.04.2018 is both "before" and "bridge"), 47 rows.
**Config / seed(s):** none (deterministic linear fits through July 2017).
**Validation result:** MAPE **17.970 %** vs. combined 07 18.193 % (**−0.222 points**) and Card 1 22.042 %. MAE €30.91 vs. €31.47 (07).
**Segment (rule):** flagged days 29.98 → **24.13 %** (−5.85 points, 47 rows); of these: after a closed holiday 29.70 → 21.49 (21 rows), before 31.22 → 29.74 (10 rows), bridge day 27.32 → 25.74 (21 rows). Unflagged days 17.88 → 17.81. On the flagged days 07 was worse than Card 1 (26.62 %); Card 9 is better than both.
**By group (MAPE, 07 → 09):** Bread 18.09 → 18.03 · Rolls 13.02 → 12.51 · Croissants 18.10 → 18.16 · Confectionery 23.20 → 23.13 · Cakes 13.64 → 13.40 · Seasonal bread 49.47 → 47.47 (56 rows). December/holiday segment 20.62 → 19.70.
**Learned effects (training, vs. a comparable day):** day before a closed holiday Bread +52 %, Rolls +33 %, Croissants +34 %, Cakes +39 %; first day after Bread +35 %, Rolls +31 %, Croissants +30 %, Cakes +22 %; bridge day Rolls +31 %, Croissants +40 %, Bread +15 %. Each rests on 4–16 training dates: rough indications only.
**Checks:** 167 passing: K27a (closed-holiday list matches training: listed ones closed in ≥ 3 of 4 years, all others always open), K27b (fixed examples, validation counts 2 / 4 / 4 by hand, typed days stay 0), K27c (date only), K11, K9, K10d, K17/K25. Before the run, K10d and K25 were red (no result, no file).
**Kaggle file:** `3_Model/output/card_09/days_around_submission.csv`, 1,830 rows; not uploaded. Test-year flags: before 18.04., 30.04.2019; after 27.12.2018, 02.01., 20.04., 02.05.2019; bridge 31.05.2019.
**Verdict:** Forecast: **adopt** by the segment rule (flagged days −5.85 ≤ −5 points; overall −0.22, within +0.2). Card 9 (= 07 + days around holidays) is the new best model. Finding: recommend accept, pending team review. Limits: 9 validation dates, so the size of the gain on these days is uncertain; most of it comes from the first day after a closed holiday (4 dates). The rule was switched from standard to segment before running (DECISIONS). Whit Monday 2018 and Reformation Day 2017 were closed but are not in the list.
**Commit:** the commit "Card 9: days around holidays" (sha in `git log`).

## 2026-12-28: Card 5 School holidays Schleswig-Holstein (Alexander)
**Change vs. previous best:** combined 07 plus one yes/no column `school_holiday` per product-group model (first card under the new way of working, DECISIONS 2026-12-28). Everything else unchanged.
**Data / features:** official KMK holiday tables 2012/13 – 2018/19, transcribed into `data/school_holidays_sh.csv` (autumn, Christmas, Easter, summer, bridge day after Ascension; weekends inside a period count; movable days per school not included). Code: `src/bakery_school_holidays.py`, switch `school_holidays=True` in `src/bakery_linear.py`; notebook [3_Model/05_school_holidays.ipynb](../3_Model/05_school_holidays.ipynb). 330 of 1,462 training sales dates (22.6 %) and 97 of 357 validation sales dates (27.2 %) are school holidays.
**Config / seed(s):** none (deterministic linear fits through July 2017).
**Validation result:** MAPE **18.204 %** vs. combined 07 18.193 % (**+0.011 points**) and Card 1 22.042 %. MAE €31.31 vs. €31.47 (07).
**By segment (MAPE, 07 → 05):** Bread 18.09 → 18.01 · Rolls 13.02 → 12.91 · Croissants 18.10 → 18.42 · Confectionery 23.20 → 23.15 · Cakes 13.64 → 13.74 · Seasonal bread 49.47 → 48.73 (56 rows) | school holiday days 19.07 → 19.76 (490 rows) · other days 17.87 → 17.64 (1,351 rows). Learned school holiday effect (from training): Bread +10 %, Rolls +22 %, Croissants +24 %, Confectionery +1 %, Cakes +7 %, Seasonal bread −26 %. On validation holiday days the forecasts got worse, so the training effect did not carry over to 2017/18 as a whole.
**Checks:** 156 passing: K21a–c (holiday dates complete, matched to the KMK tables for 2017/18 and 2018/19, day counts 102 / 99 counted by hand, boundary days, date only), K11 (exactly 07 inputs + `school_holiday`), K9 (training only), K10d, K17/K25 (saved Kaggle file). Before the run, K10d and K25 were red (no result, no file).
**Kaggle file:** `3_Model/output/card_05/school_holidays_submission.csv`, 1,830 rows; not uploaded.
**Verdict:** Forecast: **reject** by the standard rule (overall +0.01 instead of ≤ −0.5 points; guardrail Bread/Rolls/Cakes passed). Retain combined 07. Finding: recommend accept, pending team review: one yes/no school holiday column adds nothing to combined 07 on this validation year. It does not show that school holidays have no effect on revenue: month and Kiel Week already cover much of the summer, and one validation year is a single case.
**Commit:** the commit "Card 5: school holidays" (sha in `git log`).

## 2026-12-27: Week 6 reruns on Card 02

Deterministic per-group linear fits through July 2017. Same 1,841 validation rows through July 2018. Card 01: 22.042%; 02: 19.875%; incumbent combined 07: 18.193%. Differences in percentage points, negative is better.

| Card | MAPE | vs 02 | vs combined 07 | Forecast | Finding verdict | Interpretation |
|---|---:|---:|---:|---|---|---|
| [W6-03](../issues/W6-Alexander-log-target.md) | 18.927% | −0.948 | +0.734 | Reject | Accepted (descriptive) | Overall error fell versus 02, but Bread worsened by 0.47 points. The log target is not a calendar feature. |
| [W6-04](../issues/W6-Alexander-holidays.md) | 19.324% | −0.551 | +1.132 | Reject | Accepted (descriptive) | Holiday MAPE fell from 46.09% to 26.21% versus 02, but only 1.07 points versus combined 07 (seven dates). |
| [W6-07](../issues/W6-Zhouling-kiel-week.md) | 19.799% | −0.076 | +1.606 | Reject | Accepted (descriptive) | Kiel Week MAPE fell from 25.62% to 20.03% versus 02 but was 0.25 points worse than combined 07 (nine days in one event). |
| [W6-04b](../issues/W6-Zhouling-weekday-holidays.md) | 19.385% | −0.490 | +1.192 | Reject | Drop | Interactions raised overall error by 0.06 points versus holidays alone. Sparse coverage prevents a general conclusion. |

Validity: 144 checks passed, including validation-target perturbation and feature checks. [Outputs](../3_Model/output/week6/) include group and segment MAPE and MAE. One repeatedly used validation year; differences are descriptive, not causal or proof of repeatability. No Kaggle scores used. Commit title: Week 6: isolate changes on Card 02 and compare with combined 07.

## 2026-12-06: Card 1 End-to-end baseline (mean per group × weekday × month)
**Change vs. previous best:** first entry; sets the reference.
**Data / features:** course files `umsatzdaten_gekuerzt.csv`, `wetter.csv`, `kiwo.csv`; baseline = mean `Umsatz` per group × weekday × month over training 2013-07-01 – 2017-07-31 (fallback group × month, then group; not needed on any validation row). Code: `src/bakery_baseline.py`, notebook `2_BaselineModel/01_baseline.ipynb`.
**Config / seed(s):** none (deterministic).
**Validation result:** MAPE **22.04 %**, MAE 37.4 € on 1,841 rows / 357 dates (MAPE = mean over rows, every row weighted equally, as on Kaggle).
**By segment:** Bread 19.9 % · Rolls 18.9 % · Croissants 21.0 % · Confectionery 25.7 % · Cakes 19.7 % · Seasonal bread 54.3 % (56 rows) | Mon 21.5 · Tue 22.8 · Wed 22.7 · Thu 23.5 · Fri 18.4 · Sat 21.6 · Sun 23.6 | December/holiday 30.7 % (195 rows) vs. other 21.0 % | Kiel Week 19.3 % (45 rows, one Kiel Week) | summer (Apr–Sep) 19.8 % vs. winter 24.2 %.
**Notes:** mean baseline is above actual for Rolls (408 vs. 369 €) and Cakes (281 vs. 260 €): the baseline averages over years with a higher revenue level. Largest single errors: small seasonal-bread days in November and confectionery on holidays.
**Checks:** K1–K6, K6b, K8, K10, K10b, K10c, K12, K13–K18 passing (58 tests incl. can-fail tests). K17 and K18 went red first (no submission code), then green.
**Kaggle submission:** `2_BaselineModel/output/baseline_submission.csv`, same rule fitted on all sales up to 2018-07-31; 1,830 test rows (2018-08-01 – 2019-07-30), all from group × weekday × month, no fallback. Test file ids have 7 digits (YYMMDD + group), not 9 as in the sample submission. Kaggle score (reported by the team 2026-12-10): **19.512 %** MAPE.
**Verdict:** Forecast: retain as benchmark. Finding: accepted. Every later card is compared with 22.04 %.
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
**Verdict:** Finding: accepted for the validation comparison with Card 01. Forecast: **adopted** by the standard rule (overall −2.17 ≥ 0.5 points; Bread +0.04, Rolls −6.54, Cakes −4.56, none worse by more than 1 point). Not yet "good enough" (block 4): overall 19.88 % vs. the required ≤ 19.84 % (10 % below 22.04), and Bread is not lower than the baseline.
**Commit:** the commit "Card 2: linear regression per product group" (sha in `git log`).

## 2026-12-10: Card 2b Trend variants (with trend / without trend / `level_2015`)
**Change vs. previous best:** form of the revenue level in the card-2 model: straight trend (card 2), none, or a yes/no column `level_2015` (1 from 2015-07-01). Decision rule set beforehand (DECISIONS 2026-12-10): "no trend" is the default, the others must beat it by the standard rule.
**Data / features:** same prepared data as cards 1–2. Weekday (Mon = reference), month (Jan = reference), plus `trend` / nothing / `level_2015`. Code: `src/bakery_linear.py` (`trend=` setting), notebook `3_Model/02b_trend_variants.ipynb`.
**Config / seed(s):** scikit-learn `LinearRegression`, defaults; deterministic. Bootstrap: 2,000 week resamples, seed 0.
**Validation result:** with trend **19.88 %** · no trend **22.07 %** · `level_2015` **19.67 %** · baseline 22.04 %. Paired week bootstrap vs. no trend (90 %): with trend −2.19 (−3.49 to −0.90), `level_2015` −2.40 (−3.11 to −1.68), baseline −0.02 (−0.32 to +0.27). `level_2015` vs. with trend: −0.21 points (below the 0.5 margin).
**By segment (trend / no trend / `level_2015`):** Bread 19.96 / 19.81 / 19.26 · Rolls 12.33 / 19.15 / 13.52 · Croissants 20.88 / 21.45 / 18.89 · Confectionery 24.75 / 25.06 / 24.90 · Cakes 15.12 / 19.68 / 15.84 · Seasonal bread 60.31 / 55.10 / 57.48 | December/holiday 25.22 / 30.56 / 27.18 | Kiel Week 25.62 / 19.10 / 22.31 (45 rows, one Kiel Week) | summer 18.37 / 19.70 / 18.07 · winter 21.33 / 24.36 / 21.21.
**Level (mean forecast, €):** validation year, actual Rolls 369 / Cakes 260 / Croissants 160: trend 345 / 241 / 136, no trend 409 / 281 / 163, `level_2015` 379 / 262 / 149. Kaggle year vs. 2017/18 actual, Rolls: trend 339 (−8 %), no trend 401 (+9 %), `level_2015` 375 (+2 %). `level_2015` coefficients: Bread −13 €, Rolls −62 €, Croissants −29 €, Cakes −38 €.
**Notes:** "no trend" is almost the baseline (same information, as a linear model). `level_2015` puts the level closest to the actual one in both years and does not extrapolate. Its date was chosen after looking at all labelled years, incl. validation, so its validation MAPE is slightly optimistic.
**Leakage review (2026-12-10):** `level_2015` is calendar-only (canvas block 6) and fitted on training only (K9, K23). Step date chosen from training data alone (lowest training MAPE over monthly candidates 2014-01 – 2017-01): 2015-03-01 (18.54 %); 2015-07-01 ranks 6th of 37 (18.65 %). Validation MAPE with 2015-03-01 would be 19.74 % instead of 19.67 % (+0.07), so the selection bias from looking at the validation year is negligible. Validation MAPE is flat (19.3–19.8 %) for any step date from 2015-01 to 2017-01; 2015-07-01 is not the validation optimum. Caveat: the trend review was triggered by the Kaggle scores of cards 1 and 2, so the Kaggle score is no longer fully untouched for this choice.
**Checks:** all 85 passing. New: K23 (with two can-fail tests), K9, K11, K17, K22 per variant.
**Kaggle submission:** `3_Model/output/card_02b/trend_{with_trend,no_trend,level_2015}_submission.csv`. Not submitted; Kaggle is not used for the choice.
**Verdict:** both alternatives pass the rule against "no trend" (trend −2.19, `level_2015` −2.40; Bread/Rolls/Cakes none worse by more than 1 point). The rule does not say which of the two to take; they differ by 0.21 points (noise). **`level_2015` chosen by the team (2026-12-10, DECISIONS):** level closest to the actual one in both years, no extrapolation, leakage review clean. New best: **19.67 %**. Later cards build on weekday + month + `level_2015`.
**Commit:** the commit "Cards 2b and 3: trend variants, level_2015 and log target" (sha in `git log`).

## 2026-12-10: Card 3 Log target (on card 2b)
**Change vs. previous best:** card 2b (weekday, month, `level_2015`, target in €) → same features, target log(`Umsatz`), forecast turned back with exp. Effects act as percentages instead of € amounts.
**Data / features:** same prepared data. Features (K11): `weekday_Tuesday` … `weekday_Sunday`, `month_2` … `month_12`, `level_2015`. Code: `src/bakery_linear.py` (`log_target=True`, scikit-learn `TransformedTargetRegressor` with log/exp), notebook `3_Model/03_log_target.ipynb`.
**Config / seed(s):** `LinearRegression` defaults; deterministic. Bootstrap: 2,000 week resamples, seed 0.
**Validation result:** MAPE **18.73 %** (current best card 2b 19.67 %, −0.93 points; baseline 22.04 %). Paired week bootstrap card 3 − card 2b, 90 %: −1.35 to −0.52 points.
**By segment (card 3 vs. card 2b):** Bread 19.19 vs. 19.26 · Rolls 13.84 vs. 13.52 · Croissants 18.54 vs. 18.89 · Confectionery 23.13 vs. 24.90 · Cakes 14.22 vs. 15.84 · Seasonal bread 49.02 vs. 57.48 | Mon 18.2 · Tue 19.5 · Wed 18.8 · Thu 18.8 · Fri 16.3 · Sat 17.9 · Sun 21.8 (all better) | December/holiday 24.37 vs. 27.18 | Kiel Week 23.22 vs. 22.31 (worse; 45 rows, one Kiel Week) | summer 17.76 vs. 18.07 · winter 19.68 vs. 21.21.
**Level (mean forecast vs. actual, validation year):** Bread −11.6 % · Rolls +1.3 % · Croissants −9.6 % · Confectionery −2.7 % · Cakes −1.6 % · Seasonal bread −6.2 %; each about 1–4 % lower than card 2b (exp of the log forecast is closer to the median than the mean). Kaggle year vs. 2017/18 actual: Rolls 370 vs. 369 €, Bread 114 vs. 125 €.
**Effects (training, exp(coef) − 1):** Saturday vs. Monday +3 % (Confectionery) to +34 % (Croissants); Sunday Bread −46 %, Confectionery +67 %; `level_2015` −11 to −17 % for Bread, Rolls, Croissants, Cakes, about 0 for Confectionery and Seasonal bread.
**Checks:** all 96 passing. New K24 (forecasts finite, > 0, on the € scale; three can-fail tests and one pass test); K9, K11, K12, K17, K22, K24 run on the log model. K9 now unwraps the log model to compare coefficients. Card-3 checks went red first (setting missing), then green.
**Kaggle submission:** `3_Model/output/card_03/log_target_submission.csv`. Not submitted.
**Verdict:** **adopted** by the standard rule (−0.93 ≥ 0.5 points; Bread −0.08, Rolls +0.31, Cakes −1.62, none worse by more than 1 point). New best: **18.73 %**. "Good enough" (canvas block 4) is now met on validation: overall 18.73 % ≤ 19.84 % (10 % below 22.04), and Bread 19.19 < 19.91, Rolls 13.84 < 18.87, Cakes 14.22 < 19.68 are all below the baseline.
**Commit:** the commit "Cards 2b and 3: trend variants, level_2015 and log target" (sha in `git log`).

## 2026-12-10: Card 4 Holiday day types × group (H3)
**Change vs. previous best:** card 3 + four yes/no columns from the holiday calendar: `open_holiday`, `easter_whit_sunday`, `christmas_eve`, `new_years_eve` (normal day = reference). One model per group, so each group learns its own effect (equivalent to the 22 interaction columns of DECISIONS 2026-11-27). A column is used in a group only if the group sold on such a day in training: Seasonal bread gets only `christmas_eve`, `new_years_eve`.
**Data / features:** same prepared data. Features (K11, per group): weekday, month, `level_2015` + the holiday columns above. Day types from `src/bakery_holidays.py` (calendar only, K14). Code: `src/bakery_linear.py` (`holidays=True`), notebook `3_Model/04_holidays.ipynb`.
**Config / seed(s):** log target, `LinearRegression` defaults; deterministic. Bootstrap: 2,000 week resamples, seed 0.
**Validation result:** overall MAPE **18.26 %** (card 3 18.73 %, −0.48 points; week bootstrap 90 %: −0.75 to −0.24). **Holiday segment** (7 dates, 36 rows): **27.12 %** vs. 41.66 % (−14.54 points). Normal days 18.08 vs. 18.28 %.
**By day type (card 4 vs. card 3):** open holiday 16.4 vs. 43.7 (15 rows) · Easter/Whit Sunday 26.3 vs. 27.0 (10) · Christmas Eve **43.4 vs. 34.8, worse** (6) · New Year's Eve 41.3 vs. 73.0 (5).
**By segment (card 4 vs. card 3):** Bread 18.10 vs. 19.19 · Rolls 13.26 vs. 13.84 · Croissants 18.29 vs. 18.54 · Confectionery 23.10 vs. 23.13 · Cakes 13.63 vs. 14.22 · Seasonal bread 49.47 vs. 49.02 | Mon 16.8 · Tue 19.0 · Wed 18.6 · Thu 18.2 · Fri 16.1 · Sat 17.7 · Sun 21.2 | December/holiday 20.57 vs. 24.37 | Kiel Week 23.21 vs. 23.22 | summer 17.27 · winter 19.20.
**Effects (training, exp(coef) − 1, vs. a normal day with the same weekday and month):** open holiday Bread −46 %, Rolls +61 %, Croissants +63 %, Confectionery +77 %, Cakes +31 % (matches H3); New Year's Eve Cakes +721 % (×8), Bread +123 %, Rolls +99 %; Christmas Eve Bread +96 %, Confectionery +53 %. New Year's Eve for Confectionery (−31 %) and Seasonal bread (−44 %) rest on **one** training day each; Christmas Eve Confectionery on two.
**Notes:** normal days also improve slightly (−0.20): holidays no longer distort the weekday and month effects. Weak spots: Confectionery is now forecast too high on holidays (+28 to +142 %), Cakes on New Year's Eve 1,874 vs. 1,432 € (+31 %), Christmas Eve worse overall. Kaggle year: the card's planned check assumed Reformation Day 2018-10-31 and 1 May 2019 are open holidays, but both dates (and Good Friday, Christmas, New Year) are **not in the Kaggle test file** (shop closed). The 8 holiday-type dates in the test file are 2018-10-03, 2018-12-24, 2018-12-31, 2019-04-21, 2019-04-22, 2019-05-30, 2019-06-09, 2019-06-10.
**Checks:** all 128 passing. New K26 (test-year day types for the 8 dates; Good Friday not in the test file) with two can-fail tests; K11 per group with a can-fail test (Seasonal bread must not get the open-holiday column); K9, K12, K17, K22, K24 on the card-4 model; card 4 added to K10d and K25. Model checks went red first (setting missing), then green; K10d confirms cards 2–3 unchanged.
**Kaggle submission:** `3_Model/output/card_04/holidays_submission.csv`. Not submitted.
**Verdict:** **adopted** by the segment rule (holiday segment −14.54 ≥ 5 points; overall −0.48, i.e. better, not worse by more than 0.2). New best: **18.26 %**. The segment has 7 dates, so the size of the gain is a hint, not proof; the overall gain is supported by the bootstrap.
**Commit:** the commit "Card 4: holiday day types per product group" (sha in `git log`).

## 2026-12-14: Card 7 — Zhouling, Kiel Week on Card 4

**Verdict:** Forecast: retain by exception, not by the original rule. Finding: accepted for the observed validation year only.

**Change vs. previous best:** add only the published-date `KielerWoche` flag to Card 4. Keep weekday, month, level step, holiday day types and log revenue. Compare Card 4 plus the flag against Card 4 without it; Card 1 is the original benchmark.
**Config:** one deterministic linear regression per product group; same training cut-off (2017-07-31) and validation rows for all three models.
**Validation result (Card 1 / Card 4 / Card 7):** overall MAPE 22.04% / 18.26% / 18.19%; overall MAE €37.38 / €31.72 / €31.47. Kiel Week MAPE 19.35% / 23.21% / 19.78% on 45 rows across 9 days; Kiel Week MAE €43.50 / €58.79 / €46.15.
**By group, MAPE (Card 1 / Card 4 / Card 7):** Bread 19.91 / 18.10 / 18.09; Rolls 18.87 / 13.26 / 13.02; Croissants 21.03 / 18.29 / 18.10; Confectionery 25.66 / 23.10 / 23.20; Cakes 19.68 / 13.63 / 13.64; Seasonal bread 54.31 / 49.47 / 49.47. The [saved comparison](../3_Model/output/card_07/kiel_week_metrics.csv) also includes weekday, December/holidays and summer/winter.
**Validity verdict: pass.** 138 checks passed; the notebook ran top to bottom. Checked the new calendar flag against the nine expected 2019 dates, the fitted feature lists, identical validation rows, training-only fitting and local submission format. There is only one validation event, so repeatability across years is unknown.
**Question verdict under the original rule: did not qualify for adoption.** Kiel Week MAPE improved by 3.43 points versus Card 4, short of the required 5; overall MAPE improved by 0.06 points, so the guardrail passed. Card 7 also remained 0.43 points worse than Card 1 during Kiel Week. This experiment does not establish a causal or sell-out effect.
**Selection after review:** Zhouling chose Card 7 as the current best because it improved both overall and Kiel Week MAPE versus Card 4. This is a one-off exception, not evidence that the small overall gain is reliable or that the original rule passed.
**Local Kaggle forecast:** [Card 7 submission CSV](../3_Model/output/card_07/kiel_week_submission.csv), 1,830 predictions; not uploaded. No Kaggle score entered the decision.
**Commit:** find "Card 7: test Zhouling's Kiel Week flag" in Git history.

## 2026-12-17: Card 4b — product group × weekday × holiday

**Change vs. previous best:** add 48 calendar interaction flags across the per-group Card 7 models. Keep weekday, month, level step, holiday day type, Kiel Week and log target unchanged. Select observed combinations and omit the most common weekday within each group and holiday type using training rows only; unseen combinations have no extra adjustment.
**Reproduce:** run [the experiment notebook](../3_Model/04b_weekday_holiday_interactions.ipynb) top to bottom from the project environment with the prepared data. Deterministic fit; paired bootstrap: 2,000 week resamples, seed 0.
**Validation (Card 1 / Card 7 / Card 4b):** overall MAPE 22.042% / 18.193% / 18.263%; MAE €37.378 / €31.467 / €31.556. Card 4b minus Card 7: +0.070 percentage points (paired week-bootstrap 90% interval +0.016 to +0.135).
**By group, MAPE (Card 1 / Card 7 / Card 4b):** Bread 19.914 / 18.093 / 18.109 · Rolls 18.871 / 13.024 / 13.145 · Croissants 21.030 / 18.102 / 18.189 · Confectionery 25.655 / 23.196 / 23.399 · Cakes 19.680 / 13.644 / 13.617 · Seasonal bread 54.307 / 49.466 / 49.225. Holiday-day MAPE 38.317 / 27.278 / 30.757 (36 rows on 7 dates). Only 5 rows on 1 date activate an interaction. The notebook reports MAE, weekday, December/holiday, Kiel Week and season comparisons.
**Validity review:** pass for the validation comparison. Both models and the baseline score the same 1,841 rows; Card 1 and Card 7 reproduce their logged overall scores. Calendar flags passed the fixed-date, feature-list and training-only checks. The validation-focused check run passed 101 tests; 39 were deselected to exclude test/export checks. No Kaggle data was used in the experiment. Sparse holiday coverage limits inference across years.
**Question review and verdict:** do not adopt under the standard rule. Overall error increased instead of falling by at least 0.5 points; the Bread/Rolls/Cakes guardrail passed. The result answers the incremental forecast question, not whether holidays cause revenue changes or all holiday interactions are unhelpful. Retain Card 7.
**Commit:** find "Card 4b: test weekday–holiday interactions" in Git history.
