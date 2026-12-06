# Analysis plan: DataBakery

**Version:** 2026-11-27 · **Status:** draft v1. The checkpoints were confirmed by HeldDerTierwelt; the team still has to review them. Team members add their own features and the checks that go with them (see "Open questions").
**Sources:** the canvas, the decision log and the glossary as of 2026-11-27. Terms follow the glossary.

## Decision and questions

Every opening day at around 14:00, the operations manager of one bakery branch in Kiel decides how much of each of the six product groups to bake for tomorrow. Today we assume the rule is "same weekday last week". The analysis answers **A**: the expected revenue per group for tomorrow, with a range. It also answers **B**: which factors (weekday, season, holidays, Kiel Week, weather) shift demand, and by how much. **C** (suspected sell-out days) is reported as a limit: the data shows no sell-out pattern. Once a model exists, it adds a list of days with revenue far below the forecast.

## Hypotheses

1. **H1 (weekend):** all product groups sell more on Saturdays and Sundays than on Monday–Friday.
   *Analysis:* compare revenue per group, weekend vs. weekdays, in the training period only. *Expected direction:* higher on weekends. *Decision rule:* retain the weekend effect as a trusted forecasting rule only if the direction is consistent and adding the weekend pattern improves validation forecasts; otherwise report it but do not treat it as a trusted general rule.
2. **H2 (Kiel Week):** revenue is higher during Kiel Week. The sold-out part cannot be tested, because there is no sell-out signal.
   *Analysis:* compare revenue per group on Kiel Week days with comparable days and run a calendar-feature experiment. *Expected direction:* higher. *Decision rule:* retain Kiel Week as a trusted forecasting signal only if the direction is consistent and adding it improves validation performance; otherwise report the effect as uncertain. *Limit:* only 5 Kiel Weeks.
3. **H3 (open public holidays):** per group, revenue on open public holidays is higher than on the same weekday without a holiday.
   *Analysis:* holiday ratio (same weekday, 4 weeks before and after; other holidays, special days and Kiel Week excluded), 17 training holidays. *Decision rule:* supported for a group if the median ratio is ≥ 1.10 and revenue was higher on at least 13 of 17 holidays.
   *Status:* already tested (2026-11-22). Supported for rolls, croissants, confectionery and cakes; contradicted for bread. This plan records the rule afterwards. The rule itself was set before the result was seen.
4. **Model (question A):** a linear regression with calendar features (and weather as a stand-in) predicts better than the baseline.
   *Decision rule:* the model is good enough to act on if its overall MAPE in the validation period is at least 10 % lower (relative) than the baseline's, **and** its MAPE is lower than the baseline's in groups 1 Bread, 2 Rolls and 5 Cakes. If it misses this, the manager keeps the current rule, and the report says where the model fails.

## Target and unit

- **Target:** `Umsatz` (revenue, assumed €) of one product group on one day.
- **Unit (row):** date × product group, only on opening days and only for groups that are offered that day. Closed days and not-offered days are never predicted and never added as 0.
- **Moment:** the forecast for day D is made at around 14:00 on D−1. Complete sales history is available only through D−2; D−1 is incomplete and is never used.

## Data and known in advance

- **Sources:** course sales data (2013-07-01 – 2018-07-31), weather (observed), Kiel Week dates, and public holidays for Schleswig-Holstein from the `holidays` package. Special days are fixed dates or depend on the Easter date.
- **Joins:** sales ⟕ weather ⟕ Kiel Week on the date (left join). The row count stays at 9,334.
- **Data decisions** (details in the decision log): weather gaps are filled with the training monthly mean and flagged in `Wetter_fehlt`. A missing `Wettercode` becomes its own class. Peaks are kept. All years are kept, with a time trend. `id` is never a model input.
- **Holiday feature (HeldDerTierwelt):**
  - An open public holiday is every public holiday in Schleswig-Holstein except Good Friday (LÖffZG SH § 4). In the data, a date without sales means the bakery was closed.
  - Holiday day type: normal day, open public holiday, Easter/Whit Sunday, Christmas Eve, New Year's Eve. One-hot, combined with the product group (interaction).
  - Built from the calendar only.
- **Leakage boundary (canvas block 6):**
  - Sales features use data up to D−2 only. In the Kaggle test year no recent sales exist, so the baseline and all Kaggle models use none (DECISIONS 2026-12-06).
  - Calendar features are allowed.
  - Observed weather serves as a stand-in for the forecast, so results with weather are somewhat optimistic. One run without weather is the comparison.

## Split and evaluation

- **By time:** training 2013-07-01 – 2017-07-31, validation 2017-08-01 – 2018-07-31.
- **Tuning and model choice:** on the validation period only. Learned steps (filling, scaling, encoding) are fitted on training only.
- **Test period:** 2018-08-01 – 2019-07-31 (Kaggle). Used **once**, for the final estimate. No decision is taken after looking at test results.

## Baseline and success

- **Baseline:** mean revenue per product group × weekday × month over the training period (lag-free, course week 5). Fallback for an empty cell: group × month mean, then group mean. Baseline and model are scored on identical rows. Replaces "same weekday last week" (DECISIONS 2026-12-06).
- **Metrics:** MAPE (main), per group and overall. MAE in € as a secondary metric.
- **Good enough:** see hypothesis 4.
- **Segments, reported separately:** product group; weekday (Mon–Sun); December/holidays; Kiel Week; summer vs. winter. The validation year has only one Christmas, one Kiel Week, one Christmas Eve and one New Year's Eve, so these segments are single cases.

## Checkpoints

Proposed by HeldDerTierwelt on 2026-11-27; the team still has to review them. A check is marked ✅ only when it is implemented, run with `pytest checks`, and its failure test has been seen to fail for the intended reason. “Planned” means the rule is agreed in principle but is not yet implemented and verified.

### 1. Load (raw sales)
| # | Check | Source of truth | Status |
|---|---|---|---|
| K1 | 9,334 rows, 4 columns; (`Datum`, `Warengruppe`) unique; `id` = `YYMMDD`·10 + group | line count of the raw file; key definition | ✅ |
| K2 | `Umsatz` > 0, never missing | domain bound | ✅ |
| K3 | dates 2013-07-01 – 2018-07-31; 1,819 sales dates; exactly the 38 known closed days missing | calendar; fixed list from data exploration | ✅ |

### 2. Merge and weather fill
| # | Check | Source of truth | Status |
|---|---|---|---|
| K4 | row count and (`Datum`, `Warengruppe`) keys unchanged; `KielerWoche` ∈ {0, 1}; value 1 occurs on exactly 223 sales rows spanning 45 dates | sales file; Kiel Week file | ✅ |
| K5 | no row lost; no required weather value remains missing; exactly the 12 known sales dates / 70 rows are flagged; measured values are unchanged; each filled value equals the training-period monthly mean; changing post-training weather does not change fill values | raw weather; fixed gap-date list; independently calculated training-month means; perturbation test | ⏳ |
| K13 | 46 public holidays in the sales period; exactly the 20 known ones have sales; the other 26 are known closed days | fixed date list; independent calculation of 2026-11-22 | ✅ |

### 3. Features

| # | Check | Source of truth | Status |
|---|---|---|---|
| K7 | no sales-history feature for D uses revenue newer than D−2. Test: change every target value after D−2, including D−1 and D, and all history features for D stay unchanged; include lag, rolling, expanding and seasonal-history features | leakage boundary (canvas block 6) | ⏳ |
| K8 | feature data preserves the raw row eligibility: no closed date is added, no not-offered date × group is added, no zero-revenue row is invented, and (`Datum`, `Warengruppe`) remains unique; the agreed confectionery and seasonal-bread exclusions are unchanged | K1–K3; not-offered decision in `DECISIONS.md` | ⏳ |
| K14 | the holiday day type depends on the date only: shuffling `Umsatz` leaves the column identical | leakage boundary (canvas block 6) | ✅ |
| K15 | holiday day types in training 17 / 8 / 4 / 4 and in validation 3 / 2 / 1 / 1 (open public holiday / Easter-Whit Sunday / Christmas Eve / New Year's Eve), as a fixed date list. Good Friday is never an open public holiday | decision log 2026-11-26/27; LÖffZG SH § 4 | ✅ |
| K16 | holiday interaction columns: at most one 1 per row, only in the row's own product group; no column that is always 0 | definition of the interaction | ✅ |
| … | checks for the team's other features | to be added by each feature owner | open |

### 4. Split
| # | Check | Source of truth | Status |
|---|---|---|---|
| K6 | training < 2017-08-01; validation = 2017-08-01 – 2018-07-31; no test-year date anywhere | split decision | ✅ |
| K6b | 1,462 training dates and 357 validation dates (calendar days minus known closed days) | calendar + closed-day list | ⏳ |
| K9 | every learned step (imputation, scaling, encoding, feature selection and model fitting) uses training rows only. Test: change validation targets and covariates, refit from the unchanged training data, and compare fitted parameters and selected columns | split decision; fitted pipeline parameters | ⏳ |

### 5. Predictions
| # | Check | Source of truth | Status |
|---|---|---|---|
| K11 | `id`, `Umsatz`, and any target-derived validation/test value are absent from model inputs; the final feature list is recorded and checked against the leakage boundary | decision log; feature list; leakage boundary | ⏳ |
| K17 | submission header is exactly `id,umsatz`; the complete `id` series is identical to the Kaggle test file in count, values and order; ids are unique; predictions are finite, non-negative and within the agreed plausible revenue bounds | Kaggle test file; sample submission; target domain bounds | ⏳ |
| K18 | all test rows can be transformed with the same fitted feature pipeline without using test targets; no required feature is unexpectedly missing; known calendar features include the agreed 2018–2019 holiday rules | Kaggle test file; training-fitted pipeline; calendar source | ⏳ |
| K12 | weekday summaries and other ordered outputs use Monday → Sunday, never alphabetical order | project convention; output schema | ⏳ |

### 6. Metrics
| # | Check | Source of truth | Status |
|---|---|---|---|
| K10 | the baseline covers every eligible evaluated row; model and baseline use exactly the same rows; the baseline is fitted on training rows only and its fallback follows group × weekday × month → group × month → group; the MAPE definition and aggregation (overall and per group) are recorded; the baseline MAPE matches the experiment log | eligibility rule; baseline decision; experiment log | ⏳ |
| K10b | for fixed rows, the baseline equals the training mean of that group × weekday × month, computed independently from the raw file (for example, bread on Tuesday 2017-08-08 equals the mean of all bread Tuesdays in August 2013–2016); separate fixed rows exercise each fallback branch | raw sales file; baseline decision | ⏳ |
| K10c | MAE and MAPE are computed on the intended validation rows, with positive targets only; group-level and overall results can be reproduced from the saved predictions; the no-weather comparison uses the same rows and split | metric definition; saved prediction table; split decision | ⏳ |
| K19 | every reported forecast range is finite and ordered (lower ≤ point forecast ≤ upper), and its construction is fitted on training data only; the range method and coverage claim are recorded before test evaluation | range definition; training-only fitted objects | ⏳ |

## Out of scope

- Real demand on sold-out days, waste and leftovers (not in the data).
- Price effects, new products, other branches.
- Local events other than Kiel Week, until the branch location is known.
- School holidays, the days around holidays and bridge days: possible later experiments, not in the baseline.
- Converting € to pieces, until the client supplies average prices.

## Open questions

- **Team:** which features each member adds, and their checks in checkpoint 3.
- **Team:** which features go into the baseline model (proposal in the feature candidates draft).
- **Team:** the class scheme for `Wettercode`.
- **Team:** predict `Umsatz` or log(`Umsatz`)?
- **Team:** threshold for "far below the forecast" (possible sell-out days), once a model exists.
- **Team:** review and approve the revised checkpoints, especially K7–K11 and the MAPE aggregation rule.
- **Client:** average prices per group; current baking practice; whether running out is worse than leftovers; currency; the February confectionery peaks; why confectionery is absent on some open days and whether those days truly mean “not offered”; the branch location.
- **Check:** whether the Kaggle test file has rows on Reformation Day (2018-10-31) and on 1 May 2019. Both count as open public holidays.
