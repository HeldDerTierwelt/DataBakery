# Analysis plan: DataBakery

**Plan version:** 2026-11-27 · **Checkpoint review:** 2026-12-14. The team agreed to the replacement checks for K4, K5, K8, K9, K10 and K10c. The local Kaggle test file is now available; the full check suite passed (135 passed, none skipped). No Kaggle submission or leaderboard evaluation was performed.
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
4. **H4 (holiday day type × weekday):** at least one holiday–weekday combination has higher daily revenue for all six product groups than comparable non-holiday dates on the same weekday.
   *Analysis:* in the training period only, compare each holiday date with the median revenue of the same group on the same weekday within four weeks before or after. Exclude other holidays, special days and Kiel Week from comparison dates. Use the existing holiday day types, not school holidays. Scan combinations descriptively: each group needs a matched comparison and a strictly positive median percentage difference.
   *Status:* the [H4 notebook](../1_DatasetCharacteristics/Zhouling-weekday-holiday.ipynb) found no combination meeting that criterion. Only 2 of 14 combinations had comparisons for all six groups, each on a single holiday date. This is limited historical evidence, not a forecast result. [Card 4b](04b-weekday-holiday-interactions.md) separately tests whether weekday-specific holiday adjustments improve forecasts.
5. **Model (question A):** a linear regression with calendar features (and weather as a stand-in) predicts better than the baseline.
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
- **Local Kaggle input:** `data/kaggle/test.csv` contains 1,830 prediction rows across 355 dates. It supplies the date, product group and ID, not actual revenue. The IDs are seven digits (`YYMMDD` + group). Each team member keeps a local copy; Git ignores the download folder. Format and feature checks on this input do not measure forecast accuracy.

## Baseline and success

- **Baseline:** mean revenue per product group × weekday × month over the training period (lag-free, course week 5). Fallback for an empty cell: group × month mean, then group mean. Baseline and model are scored on identical rows. Replaces "same weekday last week" (DECISIONS 2026-12-06).
- **Metrics:** MAPE (main), per group and overall. MAE in € as a secondary metric.
- **Good enough:** see the model hypothesis (question A).
- **Segments, reported separately:** product group; weekday (Mon–Sun); December/holidays; Kiel Week; summer vs. winter. The validation year has only one Christmas, one Kiel Week, one Christmas Eve and one New Year's Eve, so these segments are single cases.

## Checkpoints

**Verified** means the applicable automated checks ran, including deliberate bad-data cases. **Partial** means the listed coverage is verified but part of the checkpoint remains open. **Conditional** means the check is implemented but needs an input not available in this checkout. **Deferred** means the check belongs to a later experiment or a feature not currently used.

### 1. Load (raw sales)
| # | Check | Source of truth | Status |
|---|---|---|---|
| K1 | 9,334 rows, 4 columns; (`Datum`, `Warengruppe`) unique; `id` = `YYMMDD`·10 + group | line count of the raw file; key definition | ✅ |
| K2 | `Umsatz` > 0, never missing | domain bound | ✅ |
| K3 | dates 2013-07-01 – 2018-07-31; 1,819 sales dates; exactly the 38 known closed days missing | calendar; fixed list from data exploration | ✅ |

### 2. Merge and weather fill
| # | Check | Source of truth | Status |
|---|---|---|---|
| K4 | Exactly the original date × product group keys, without duplicates; every flag matches the Kiel Week date list, not just the totals (223 sales rows, 45 dates) | Raw sales keys and raw Kiel Week calendar | ✅ Verified |
| K5 | No row lost; 12 dates / 70 rows flagged; measured values unchanged; filled cells match independent monthly means on training sales dates, counting each day once; changing later weather cannot change the fill values | Raw sales dates and raw weather; fixed gap-date list; validation-weather perturbation | ✅ Verified |
| K13 | 46 public holidays in the sales period; exactly the 20 known ones have sales; the other 26 are known closed days | fixed date list; independent calculation of 2026-11-22 | ✅ |

### 3. Features

| # | Check | Source of truth | Status |
|---|---|---|---|
| K7 | No sales-history feature for D uses revenue newer than D−2. If such a feature is introduced, change all newer revenue and verify it stays unchanged | Leakage boundary (canvas block 6) | Deferred: current models are lag-free |
| K8 | Exactly the eligible raw sales keys in each agreed split, including its first and last eligible dates; no added closed or not-offered rows, duplicate keys or zero revenue | Raw sales and fixed split dates; not-offered decision | ✅ Verified |
| K14 | the holiday day type depends on the date only: shuffling `Umsatz` leaves the column identical | leakage boundary (canvas block 6) | ✅ |
| K15 | holiday day types in training 17 / 8 / 4 / 4 and in validation 3 / 2 / 1 / 1 (open public holiday / Easter-Whit Sunday / Christmas Eve / New Year's Eve), as a fixed date list. Good Friday is never an open public holiday | decision log 2026-11-26/27; LÖffZG SH § 4 | ✅ |
| K16 | holiday interaction columns: at most one 1 per row, only in the row's own product group; no column that is always 0 | definition of the interaction | ✅ |
| … | checks for the team's other features | to be added by each feature owner | open |

### 4. Split
| # | Check | Source of truth | Status |
|---|---|---|---|
| K6 | training < 2017-08-01; validation = 2017-08-01 – 2018-07-31; no test-year date anywhere | split decision | ✅ |
| K6b | 1,462 training dates and 357 validation dates (calendar days minus known closed days) | Calendar + closed-day list | ✅ Verified |
| K9 | Change validation targets and inputs separately. Neither may change fitted parameters or selected columns. Only target changes must also leave forecasts unchanged. Extend fitted-state checks when new learned preprocessing is introduced | Fixed split and unchanged training data; fitted model parameters and columns; K5 verifies weather filling separately | ✅ Verified for current models |

### 5. Predictions
| # | Check | Source of truth | Status |
|---|---|---|---|
| K11 | Fitted models use exactly the agreed feature columns, excluding raw keys and target; review new feature definitions against the leakage boundary | Agreed feature list and leakage boundary | ✅ Verified for current models |
| K17 | Project-generated CSV has header `id,umsatz`, exactly the original test IDs in order, and finite, strictly positive forecasts | Kaggle test file; project export format; forecast domain | ✅ Verified locally; Kaggle header acceptance and further plausible bounds still open |
| K18 | Test IDs encode the original date and group; every test row gets a forecast; appending later sales does not alter it; holiday flags match the test-year calendar (K26) | Kaggle test file, training cutoff and fixed calendar dates | ✅ Verified with the downloaded test file |
| K12 | Weekday summaries use Monday → Sunday, never alphabetical order | Project convention | ✅ Verified |

### 6. Metrics
| # | Check | Source of truth | Status |
|---|---|---|---|
| K10 | Every eligible row gets a finite, positive baseline forecast; validation revenue cannot influence the baseline; the reported baseline MAPE matches the logged result | Validation keys, training cutoff, recorded baseline; K10b independently checks the formula | ✅ Verified |
| K10b | Check a fixed forecast against the raw training mean for the same group, weekday and month; use separate fixed cases to check both fallback levels | Raw sales file and baseline decision | ✅ Verified |
| K10c | Match saved prediction keys and actual revenues to the raw validation rows, then independently recompute overall and per-group MAE and MAPE; apply the same rows and split to the future weather/no-weather comparison | Raw validation sales, fixed split dates and metric definitions | Partial: baseline and linear-model metric checks verified; weather comparison deferred |
| K19 | Check finite, ordered range endpoints, verify the fit uses training only, and measure validation coverage before test evaluation | Training residuals, actual validation revenue and forecast-range experiment rule | Deferred: forecast-range experiment |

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
- **Team:** decide whether to add plausible submission revenue bounds beyond strictly positive, finite forecasts.
- **Client:** average prices per group; current baking practice; whether running out is worse than leftovers; currency; the February confectionery peaks; why confectionery is absent on some open days and whether those days truly mean “not offered”; the branch location.
- **Resolved:** the downloaded test file has no rows on Reformation Day (2018-10-31) or 1 May 2019. Neither date needs a submission row.
- **Team:** confirm the header Kaggle requires before the final upload. The downloaded sample uses `id,Umsatz`; the project exporter and K17 currently use `id,umsatz`. The local check does not establish that Kaggle accepts both.
