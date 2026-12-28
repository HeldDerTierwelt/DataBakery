# Agentic Data Science Canvas

**Project:** DataBakery
**Team:** c-avery, zzhang-90, HeldDerTierwelt, Hyun-Jin Lee (GitHub handle tbd)
**Version:** 2026-11-17

> Owners: 👤 human decides · 🤖 agent drafts, human approves.
> Keep each block short. Details go in linked files; decisions go in `DECISIONS.md`.

---

## Problem

### 1. Decision 👤
<!-- Who decides what, when and how often? What happens today without this analysis? -->
**Decision-maker:** the bakery's operations manager (single branch).
**Decision:** how much of each product group (1 Bread, 2 Rolls, 3 Croissants, 4 Confectionery, 5 Cakes, 6 Seasonal bread) to bake for tomorrow.
**When / how often:** every opening day, plan fixed around 14:00 the day before. Closed holidays are not planned.
**Output:** expected sales value (€ revenue) per group. Converted to pieces once the client supplies average prices per group (see Open questions).
**Scope notes:** Seasonal bread (6) only October–January. Confectionery (4) days without an entry still to be clarified (block 7).
**Today (assumed):** the manager bakes roughly what sold on the same weekday last week. To be confirmed by the client.

### 2. Questions 👤
<!-- The analysis questions that would change the decision. For each: what the data can answer, and what it cannot. -->
- **A (main):** What revenue (€) should we expect per product group tomorrow, and within what range? The range lets the manager decide whether to bake above or below the forecast.
- **B (explaining):** Which factors shift demand per group, and by how much? Candidates: weekday, season, holidays, Kiel Week, temperature, rain.
  Hypotheses to test (chosen by the team, 2026-11-22):
  - **H1 (weekend):** All product groups sell more on weekends (Sat, Sun) than on weekdays (Mon–Fri).
  - **H2 (Kiel Week):** Sales are higher during Kiel Week, and there are more sold-out days. *Note:* only the revenue part can be tested. Sold-out days cannot be seen in the data (see C), and there are only 5 Kiel Weeks.
  - **H3 (holidays):** Per product group, revenue is higher on public holidays (Schleswig-Holstein) on which the shop is open (20 of 46; 17 in training) than on the same weekday without a holiday. Special days (Easter/Whit Sunday, Christmas Eve, New Year's Eve) separately; school holidays not part of H3. *Limit:* only 4 cases per holiday. Plan: [docs/h3-holidays-plan.md](docs/h3-holidays-plan.md).
- **C (sold out):** On which days did a group probably sell out, so that more could have been sold? Answered only from the sales data. No sold-out records exist and none will be collected. /explore-data found **no detectable sell-out pattern** (no ceiling in revenue). The answer is reported as that limit, plus, once a model exists, a list of days with revenue far below the forecast, each labelled "possible sell-out or low demand – not distinguishable".

**What the data cannot answer:** real demand on sold-out days (sales are capped by what was baked), sold-out days themselves, waste/leftovers, the effect of prices or new products, local events other than Kiel Week, other branches. Patterns around Christmas, Kiel Week and the seasonal-bread season rest on only 5 cases each.

### 3. Audiences 👤
<!-- Who receives which result, in which form? At least: the decision-maker and the technical reader. -->
- **Operations manager (decision-maker):** short memo, answer first. It gives expected € per group for a typical week, the range, and when not to trust the forecast (December, Kiel Week, suspected sell-out days). Plus a simple daily table per group.
- **Technical reader (course instructors, future team):** README and notebooks that run top to bottom, `experiments/LOG.md`, `DECISIONS.md`.
- **Course presentation:** told from the manager's point of view (decision → answer → limits), with method details in the backup slides.

### 4. Success 👤
Analysis plan: [bakery revenue forecast](issues/plan-bakery-revenue-forecast.md).
<!-- Metric(s), the baseline to beat, what is good enough to act on. Which errors are worse than others? -->
- **Metric:** MAPE (main), per group and overall. MAE in € as the figure the manager can picture.
- **Baseline:** mean revenue per product group × weekday × month over the training period (lag-free, so it also works for the Kaggle year; course week 5). Replaces "same weekday last week" (DECISIONS 2026-12-06).
- **Good enough to act on:** overall MAPE at least 10% lower than the baseline (relative), **and** lower MAPE than the baseline in each of groups 1 Bread, 2 Rolls, 5 Cakes.
- **Error cost:** treated as symmetric for now. Whether running out is worse than leftovers is an open question for the client.
- **H3** counts as supported for a group at a median holiday ratio ≥ 1.10 on at least 13 of 17 training holidays (details in the plan).
- **Split (by time):** train 2013-07-01 – 2017-07-31; validation 2017-08-01 – 2018-07-31. The course's held-back period after 2018-07-31 is used once, at the end.
- **Segments reported separately:** product group; weekday (Mon–Sun); December/holidays; Kiel Week; summer vs. winter. The validation year holds only one Christmas and one Kiel Week, so segment results there are single cases.
- **Analysis plan:** [issues/plan-databakery.md](issues/plan-databakery.md) (draft v1, 2026-11-27).

---

## Data and method

### 5. Data 🤖
<!-- Sources, unit of observation, period covered, keys, known gaps. Link the data fact sheet. -->
Details: [docs/data-fact-sheet.md](docs/data-fact-sheet.md). Source: meteolytix GmbH via the opencampus.sh course; one branch in Kiel; license not stated.
- **Sales:** 9,334 rows; one row = date × product group, only for days with sales. 2013-07-01 – 2018-07-31. Key (`Datum`, `Warengruppe`) is unique; no missing values. **Currency not stated** (probably €).
- **Gaps:** 38 dates with no rows (26 public holidays, 12 other days). Group 4 is missing on 53 open days, none after 2016-07. Group 6 only late Oct – early Jan, with 15 in-season gaps.
- **Peaks:** Cakes on 31 Dec (about 6× the median), Bread before Easter, the day after a 3-day closure (2014-05-05). Revenue level fell about 17% from 2014 to 2016.
- **Weather:** 2012-01-01 – 2019-08-01, one row per date. 3 sales dates have no weather row. `Bewoelkung` missing on 10 days (2017-10-30 – 11-08). `Wettercode` missing on 669 days, mostly on clear, warm days, so not random. Wind speed unit unclear.
- **Kiel Week:** 9 days per year. 5 Kiel Weeks (2014–2018) fall in the sales period.
- **Public holidays (SH):** from the Python package `holidays` (pinned in `uv.lock`). 46 in the sales period: 20 open, 26 closed.
- **Joins** on `Datum` (left) keep 9,334 rows.
- **Sell-out signal:** none visible (no ceiling in revenue). See fact sheet §1.

### 6. Known in advance 👤
Analysis plan: [bakery revenue forecast](issues/plan-bakery-revenue-forecast.md).
<!-- What information is available at the moment the result is needed? Everything else is leakage. -->
**Moment:** around 14:00 on day D−1, for day D.
- **Sales history:** complete up to **D−2** only. Every lag or rolling feature uses data up to D−2 at the latest. D−1 (today) is incomplete, so it is never used. In the Kaggle test year no recent sales exist at all, so the baseline and all Kaggle models use no sales history (DECISIONS 2026-12-06).
- **Weather for D:** only a forecast exists at that moment. Observed weather serves as a stand-in for the forecast, so results with weather are **somewhat optimistic**. One model run without weather shows how much weather contributes.
- **Calendar:** weekday, month, public and school holidays (Schleswig-Holstein), Kiel Week dates. All are known months ahead.
  - **Holiday day type** (normal day / open public holiday / Easter-Whit Sunday / Christmas Eve / New Year's Eve): built from the `holidays` package and fixed dates. Fixed years ahead, so no leakage. Built from the calendar only, never from sales. By law (LÖffZG SH § 4) the bakery may open on every public holiday except Good Friday, so all of them count as open; the bakery knows its own closures in advance. In the data, a date without sales means closed. Owner: HeldDerTierwelt (DECISIONS 2026-11-26).
- **Not known:** sales of any group on D or D−1; observed weather on D (only as a stand-in, see above); sell-out status.
- Checks K7 and K14 guard this boundary; see the [analysis plan](issues/plan-databakery.md).

### 7. Data decisions 👤
Analysis plan: [bakery revenue forecast](issues/plan-bakery-revenue-forecast.md).
<!-- Joins, missing values, encodings, exclusions, each with a reason. Link the entries in DECISIONS.md. -->
See `DECISIONS.md` (2026-11-22, /explore-data). Summarised in the [analysis plan](issues/plan-databakery.md), section "Data and known in advance".
- **Joins:** sales ⟕ weather ⟕ Kiel Week on `Datum` (left). `KielerWoche` missing → 0.
- **Closed days (38 dates without any row):** not predicted and not evaluated. Never added as 0.
- **Confectionery gaps (53 open days):** treated as "not offered". The rows are left out of training and evaluation, never filled with 0.
- **Seasonal bread:** predicted only on days it is on offer (the season start is set by the manager). In-season gaps are handled like confectionery gaps.
- **Baseline fallback:** a group × weekday × month cell without training rows falls back to the group × month mean, then the group mean. Model and baseline are scored on identical rows (DECISIONS 2026-12-06).
- **Missing weather:** rows are **kept**. Missing cloud cover, temperature or wind is filled with the training mean of the same calendar month; `Wetter_fehlt` = 1 flags the 12 dates (70 rows; 64 in the validation year). The same rule fills the 13 dates without weather in the test year. Decision 2026-11-24 (replaces the drop of 2026-11-22).
- **Holiday day type:** four day types (open public holiday, Easter/Whit Sunday, Christmas Eve, New Year's Eve) plus normal day as reference; one-hot and combined with the product group (interaction). Built from the calendar only. DECISIONS 2026-11-27.
- **Weather code:** grouped into a few classes; "missing" becomes its own class, "no notable weather". The class scheme is set at feature building.
- **Peaks** (31 Dec, Easter, day after a closure, February Sundays): kept as real demand, to be explained with calendar features.
- **Revenue drop 2014→2016:** all years kept with a time-trend feature; training from 2016 onward is run as one comparison experiment.
- **Units:** currency written as € ("not stated in the source, assumed €"). Wind speed used unchanged.
- **`id`:** never a model input (it encodes the date).
- **Question C:** "no detectable sell-out pattern in daily revenue" is reported as a limit. Once a model exists, days with actual revenue far below the forecast are listed as "possible sell-out or low demand – not distinguishable".

### 8. Checks 🤖
Confirmed checkpoint plan: [bakery revenue forecast](issues/plan-bakery-revenue-forecast.md).
<!-- Checkpoints and the invariants that must hold at each (row counts, keys, date ranges, IDs, baseline). Link checks/. -->
Run with `uv run pytest checks`. Confirmed by the team on 2026-11-22.
**Status (2026-11-22):** K1–K6 implemented and passing: [checks/invariants.py](checks/invariants.py) holds the checks, [checks/test_data_loads.py](checks/test_data_loads.py) and [checks/test_prepare.py](checks/test_prepare.py) run them on the real data, and [checks/test_checks_can_fail.py](checks/test_checks_can_fail.py) proves each one fails on deliberately broken data. They test the pipeline steps in [src/bakery_prep.py](src/bakery_prep.py). K7–K12 are still to be written, once features, baseline and model exist. K13 (added 2026-11-22 for H3) is implemented and passing: [checks/test_holidays.py](checks/test_holidays.py), with the holiday code in [src/bakery_holidays.py](src/bakery_holidays.py).

| # | Checkpoint | Invariant |
|---|---|---|
| K1 | raw sales | 9,334 rows, 4 columns; (`Datum`, `Warengruppe`) unique; `id` = `YYMMDD`·10 + group |
| K2 | raw sales | `Umsatz` > 0, never missing |
| K3 | raw sales | dates 2013-07-01 – 2018-07-31; 1,819 sales dates; exactly the 38 known closed days missing |
| K4 | after joins | row count unchanged; `KielerWoche` ∈ {0, 1}; 223 rows / 45 dates = 1 |
| K5 | after weather-gap fill | no row lost; no missing weather left; exactly the 12 known dates / 70 rows flagged; measured values unchanged; fill values unchanged when post-training weather changes (no leakage) |
| K6 | split | training < 2017-08-01; validation = 2017-08-01 – 2018-07-31; no test-year date anywhere |
| K7 | features | no sales-history feature for D uses data newer than D−2 |
| K8 | prepared data | no added zero-revenue rows (closed days, not-offered days) |
| K9 | preprocessing | learned steps fitted on the training period only |
| K10 | baseline | covers every evaluated row; its MAPE matches `experiments/LOG.md` |
| K11 | model inputs | `id` not among the features |
| K12 | outputs | weekdays ordered Monday → Sunday |
| K13 | public holidays (`holidays` package) | 46 public holidays (SH) in the sales period; exactly the 20 known ones have sales; the other 26 are all known closed days |
| K6b | split | 1,462 training dates and 357 validation dates (calendar days minus known closed days) |
| K10b | baseline | for a few fixed rows, the baseline equals the training mean of that group × weekday × month, computed independently from the raw file; one row per fallback branch |
| K14 | holiday feature | the holiday day type depends on the date only: shuffling `Umsatz` leaves it identical |
| K15 | holiday feature | day types in training 17 / 8 / 4 / 4, in validation 3 / 2 / 1 / 1 (fixed date list); Good Friday never an open public holiday |
| K16 | holiday feature | interaction columns: at most one 1 per row, only in the row's own group; no column always 0 |
| K17 | submission | header `id,umsatz`; ids exactly those of the Kaggle test file, none missing or duplicated; all values > 0 |
| K18 | test forecast | test ids are YYMMDD + group and match `Datum`/`Warengruppe`; test year starts 2018-08-01; every test row gets a forecast; revenue dated after 2018-07-31 does not change it |
| K23 | level column (card 2b) | `level_2015` is 0 before 2015-07-01 and 1 from that date; built from the date only |
| K24 | forecasts (card 3) | every forecast finite and > 0; mean forecast per group 0.5–2 × training mean (no log values left) |
| K22 | test forecast (card 2) | mean forecast per group in the Kaggle year within ±20 % of the last labelled year's mean (catches a runaway trend; does **not** catch a level error of 5–10 %) |
| K10d | model results | validation MAPE of cards 2, 2b (all three variants) and 3 equals the value in `experiments/LOG.md` (list in `checks/invariants.py`, `MODEL_RUNS`; extend with every new card) |
| K26 | holiday feature, Kaggle year (card 4) | exactly the 8 known test-year dates have a holiday day type, each the expected one; Good Friday 2019-04-19 not in the test file |
| K25 | saved Kaggle files | every saved file in `3_Model/output/card_*/` has the Kaggle format (K17) and equals what the current code produces (no stale file) |

**Added 2026-11-27** with the [analysis plan](issues/plan-databakery.md): K6b, K10b and K14–K17, confirmed by HeldDerTierwelt, still to be reviewed by the team. K14–K16 implemented and passing (2026-11-27): [checks/test_holiday_feature.py](checks/test_holiday_feature.py), code in [src/bakery_holidays.py](src/bakery_holidays.py), notebook [0_DataPreparation/alexander-holidays.ipynb](0_DataPreparation/alexander-holidays.ipynb). K6b, K10b and K17 not implemented yet. **Update 2026-12-06 (card 1):** K6b, K8, K10, K10b, K10c, K12 implemented and passing ([checks/test_baseline.py](checks/test_baseline.py)); K17, K18 wait for the Kaggle test file. **Update 2026-12-06:** K17 and K18 implemented and passing (58 tests); they need `data/kaggle/test.csv` (not in the repository) and are skipped without it. Plausible revenue bounds for K17 (plan) are not agreed yet, so not checked. The checkpoints per pipeline stage, each with its source of truth, are in the plan.

---

## Evidence and action

### 9. Experiments 🤖

**Week 6 reruns (2026-12-27):** start from [02](issues/02-linear-regression-core.md), judge against combined 07, report 01 alongside. [W6-03](issues/W6-Alexander-log-target.md) · [W6-04](issues/W6-Alexander-holidays.md) · [W6-07](issues/W6-Zhouling-kiel-week.md) · [W6-04b](issues/W6-Zhouling-weekday-holidays.md). W6-03 is supplementary; W6-04b combines holiday terms and interactions. Forecast: reject all four and retain combined 07. Findings: accept W6-03, W6-04 and W6-07 as validation observations; drop W6-04b as an improvement. The numbered history below is unchanged.
<!-- Experiment cards and their status; best result so far vs. baseline. Link experiments/LOG.md. -->
Cards adopted 2026-12-06 (DECISIONS). Results: [experiments/LOG.md](experiments/LOG.md). Current best by observed overall validation MAPE: **Card 9b (Card 9 plus two days before closed holidays and between the years), 17.79%** (adopted 2026-12-28 as an exception, to be confirmed by the team; Card 9: 17.97%; combined 07: 18.19%; Card 4: 18.26%; baseline: 22.04%). Zhouling had chosen Card 7 as an exception after seeing the results; its original segment rule was not met. "Good enough" (block 4) is met on validation since card 3.
Rules: **standard** = overall MAPE ≥ 0.5 points lower, groups 1/2/5 at most 1 point worse; **segment** = segment MAPE ≥ 3 points lower, overall at most 0.2 points worse (5 points until 2026-12-28; lowered after Cards 7 and 9b, see [DECISIONS](DECISIONS.md); cards run earlier keep the rule they ran with).

**Way of working from 2026-12-28 ([DECISIONS](DECISIONS.md)):** each new card adds one change to the **current best model** (now Card 9b = 2b + 3 + 4 + Kiel Week + days around holidays incl. two days before and between the years) and is judged against it by its rule. If adopted, it becomes the new best model. Card numbers are names, not an order; names describe the content. Card 10 is no longer a separate step. To be confirmed by the team.

| # | Card | Rule | Blocked by | Status |
|---|---|---|---|---|
| 1 | [End-to-end baseline (mean per group × weekday × month)](issues/01-baseline.md) | — | — | done (MAPE 22.04 %, Kaggle file written) |
| 2 | [Linear regression per group: weekday, month, trend (+ H1 run)](issues/02-linear-regression-core.md) | standard | 1 | adopted (MAPE 19.88 %) |
| 2b | [Trend variants: with trend / without / `level_2015`](issues/02b-trend-variants.md) | standard vs. no trend | 2 | adopted: **`level_2015`** (MAPE 19.67 %; trend 19.88 %, no trend 22.07 %) |
| 3 | [Log target](issues/03-log-target.md) | standard | 2b | adopted (MAPE 18.73 %) |
| 4 | [Holiday day type × group (H3)](issues/04-holidays.md) | segment | 3 | adopted (MAPE 18.26 %; holiday dates 27.1 vs. 41.7 %) |
| 4b | [Product group × weekday × holiday (H4)](issues/04b-weekday-holiday-interactions.md) | standard | 7 | not adopted (18.26% vs. 18.19%; active on one validation date) |
| 5 | [School holidays SH](issues/05-school-holidays.md) | standard | 7 | not adopted (18.20 % vs. 18.19 % for 07; school holiday days worse) |
| 6 | [Weather (upper bound)](issues/06-weather.md) | standard | 3 | open |
| 7 | [Kiel Week (H2), Zhouling](issues/07-kiel-week.md) | segment | 4 | adopted by Zhouling's exception; original rule missed (Kiel Week −3.43 points, overall −0.06 points); basis of Card 9 |
| 8 | [Smooth season instead of month](issues/08-smooth-season.md) | standard | 9b | not adopted (17.30 % vs. 17.79 %: −0.488 points, needed −0.5; gain mostly seasonal bread) |
| 9 | [Days around holidays](issues/09-days-around-holidays.md) | segment | 7 | adopted (MAPE 17.97 %; flagged days 24.13 vs. 29.98 %, 9 dates); basis of Card 9b |
| 9b | [Two days before closed holidays, between the years](issues/09b-two-days-before-between-years.md) | segment | 9 | **adopted as exception, current best** (MAPE 17.79 %; rule missed: flagged days −3.29 points, needed −5; with Card 9 vs. 07: −5.10 points) |
| 10 | [Combine adopted changes](issues/10-combine.md) | not worse than best single | 4–9 | open |
| 11 | [Gradient boosting on residuals](issues/11-boosting-residuals.md) | standard | 10 | open |
| 12 | [Tune the boosting](issues/12-tuning.md) | standard | 11 | open |
| 13 | [Ensemble linear + boosting](issues/13-ensemble.md) | standard | 12 | open |
| 14 | [Forecast range (80 %)](issues/14-forecast-range.md) | coverage 75–85 % | 13 | open |
| 15 | [Final run and Kaggle submission](issues/15-final-run.md) | — (test used once) | 14 | open |

### 10. Findings 🤖

**Week 6 — accepted validation findings** ([experiment log](experiments/LOG.md)). Overall MAPE fell from 22.04% for 01 to 19.88% for 02 and 18.19% for combined 07. These are comparisons on one year, not guarantees.

- **W6-03:** Learning log revenue instead of euros reduced overall MAPE to 18.93% from 19.88%, but errors rose for Bread and Rolls.
- **W6-04:** Adding holiday types to 02 reduced holiday MAPE from 46.09% to 26.21% across seven dates.
- **W6-07:** Adding the Kiel Week flag to 02 reduced event MAPE from 25.62% to 20.03% during the single validation event. Combined 07 scored 19.78% on those days.
<!-- What we learned, how sure we are, and what the data cannot tell. -->
- **H3 (2026-11-22): supported for rolls, croissants, confectionery and cakes; contradicted for bread.** On open public holidays, compared with the same weekday in the 4 weeks around, typical revenue was rolls +78 %, croissants +90 %, confectionery +98 %, cakes +33 %, bread −41 % (15–17 of 17 training holidays point the same way per group). The D−7 baseline misses on these days by 26–49 % too low (bread: about 1.8× too high). *How sure:* direction clear, size uncertain (17 days, 4 per holiday, almost all Mondays/Thursdays; weekend holidays showed a much smaller effect). Sell-outs unknown. Special days: New Year's Eve cakes about 7×. Details: [Alexander-Holidays.ipynb](1_DatasetCharacteristics/Alexander-Holidays.ipynb).

### 11. Recommendation 👤

Plan bread and rolls separately because their sales patterns differ on weekdays and holidays. In the validation year, average absolute percentage error fell from 22.04% for the usual sales by weekday and month to 19.88% for the first linear model and 18.19% for the combined model. We saw only one Kiel Week that year, so we cannot tell whether the improvement during the event will repeat, and sales records do not show when products sold out.
<!-- What the decision-maker should do, under which conditions. Signed off by the team. -->

---

## Open questions
<!-- Parking lot. Each item names who resolves it. -->
- Average price per product group, to convert € into pieces. **Client** (via team).
- How is the baking quantity decided today? We assume "same weekday last week". **Client** (via team).
- Is running out (too little baked) worse than leftovers (too much), and for which groups? Decides whether to bake above the forecast. **Client** (via team).
- What is "far below the forecast" for the possible-sell-out list (threshold)? **Team**, once the first model exists.
- Currency of `Umsatz` (assumed €). **Client** (via team).
- Why does confectionery peak on some February Sundays (2014-02-09, 2014-02-23, 2015-02-22, 2016-02-21)? **Client** (via team).
- Confectionery (4) has no entry on 53 days. They are mostly busy days (December, next to closures, 2013–2015) and fade out by 2016. Was it not offered, or not recorded? **Client** (via team). Handling in the data: Q2 of /explore-data.

- Do the days around public holidays (e.g. the day before Good Friday, the day after Easter Monday) sell differently? Not part of H3; possible own hypothesis. **Team**.
- Idea from the H3 analysis: does an open holiday sell like a Sunday (quick check: only 6–18 % above nearby Sundays)? Could become a simple model feature. See [docs/h3-holidays-plan.md](docs/h3-holidays-plan.md), "Ideas for later". **Team**.

## Decision log
See `DECISIONS.md`.
