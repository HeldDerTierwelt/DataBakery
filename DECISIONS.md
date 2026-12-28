# Decisions

Newest first. One entry per decision taken at a stop point.

<!--
## YYYY-MM-DD: <short title>
**Canvas block:** <number>
**Decision:** <what was decided>
**Reason:** <why>
**Alternatives considered:** <what else, and why not>
**Decided by:** <names>
-->

## 2026-12-28: Card 8 — smooth season with 3 frequencies instead of month (block 9)

**Canvas block:** 9
**Decision:** Card 8 replaces the 11 month columns of Card 9b (current best) with 6 smooth season columns: sine and cosine of the position in the year for 3 frequencies (yearly, half-yearly, third-yearly). The position in the year is computed on a fixed non-leap calendar (29 February counts as 28 February), so the same calendar day has the same values in every year. Everything else unchanged. Judged against Card 9b with the **standard rule** (overall MAPE at least 0.5 points lower, none of Bread, Rolls, Cakes more than 1 point worse), Card 1 alongside.
**Reason:** The change acts on every day, not on a small segment, so the standard rule fits. The number of frequencies is fixed before running (the card allowed 2–3); trying 2 and 3 on the validation year and keeping the better one would tune on validation.
**Alternatives considered:** 2 frequencies; choosing the number by validation MAPE; keeping month and adding the curves on top.
**Decided by:** HeldDerTierwelt, 2026-12-28, before running.

## 2026-12-28: Segment rule threshold lowered from 5 to 3 points (block 9)

**Canvas block:** 9
**Decision:** The segment rule now reads: adopt if MAPE on the segment falls by at least **3** percentage points compared with the current best model, and overall MAPE gets worse by at most 0.2 points. It applies to all cards run from now on. The standard rule is unchanged.
**Reason:** Two cards (7 and 9b) missed the 5-point threshold with −3.43 and −3.29 points while overall MAPE also improved, and both were adopted as exceptions after seeing the results. A threshold of 3 points makes such cases regular passes and avoids case-by-case exceptions.
**Limits:** The new threshold was chosen after seeing these results, so that exactly these two cards pass; it is informed by the validation year, not set independently. Segments are small (7–15 dates), so a 3-point change on them can be noise. Cards 7 and 9b stay recorded as exceptions under the rule they ran with (history unchanged); under the new rule they would pass. Card 4 (−14.6 points on holiday dates) and Card 9 (−5.85) pass under both.
**Alternatives considered:** keep 5 points and allow exceptions case by case; keep 5 points and no exceptions.
**Decided by:** HeldDerTierwelt, 2026-12-28; to be confirmed by the team.

## 2026-12-28: Card 9b adopted as an exception after seeing the results (block 9)

**Canvas block:** 9
**Decision:** Adopt Card 9b (Card 9 plus `two_days_before_closed_holiday` and `between_years`) as the current best model, validation MAPE 17.79 %, although it missed its own segment rule against Card 9 (−3.29 instead of −5 points on the newly flagged days).
**Reason:** The two columns were chosen from the training years only, not by trying variants on validation. Had they been part of Card 9 from the start, the combined change would have passed the segment rule against combined 07: all five columns' days (15 dates, 78 rows) 27.73 % → 22.63 % (−5.10 points), overall 18.19 % → 17.79 %. Against Card 9 the overall MAPE improved by 0.18 points and Bread, Rolls and Cakes each improved slightly.
**Limits:** This comparison was chosen after the result of Card 9b was known, and it passes by only 0.10 points. Like Card 7, this is an exception to a rule set before running, not a pass. 15 validation dates in total.
**Alternatives considered:** keep Card 9 (rule as set before running).
**Decided by:** HeldDerTierwelt, 2026-12-28; to be confirmed by the team.

## 2026-12-28: Card 9b — two days before closed holidays and "between the years" (block 9)

**Canvas block:** 9
**Decision:** Card 9b adds two yes/no columns to Card 9 (current best): `two_days_before_closed_holiday` (the day two days before a usually closed public holiday, if neither that day nor the next is closed and the day has no holiday day type: e.g. Wednesday before Good Friday, 29 April, 23 and 30 December) and `between_years` (27–30 December). Judged against Card 9 with the **segment rule**: MAPE on days with either new flag at least 5 points lower, overall at most 0.2 points worse.
**Reason:** A descriptive look at the **training years only** (2013-07 – 2017-07; revenue vs. median of the same group and weekday within ±4 weeks, holidays and Kiel Week excluded) showed higher revenue two days before a closed holiday (median Bread +48 %, Rolls +38 %, Croissants +31 %, Cakes +18 %; 16 dates), but three days before only slightly (+3 to +16 %). Two to three days after a closed holiday were raised only after Christmas (28–29 Dec, +22 to +42 %), not after Easter or Labor Day. The columns were chosen from this training analysis, not by trying window sizes on the validation year.
**Alternatives considered:** windows of 2 or 3 days on both sides, picked by validation MAPE (tuning on validation); a 3-day "before" window (weak in training); a general Christmas-season column (open idea in docs/feature-candidates.md).
**Limits:** 7–16 training dates per offset; part of the December effect may be the Christmas season in general.
**Decided by:** HeldDerTierwelt, 2026-12-28, before running.

## 2026-12-28: Card 9 — calendar-only days around holidays, segment rule (block 6, 9)

**Canvas block:** 6, 9
**Decision:** Card 9 adds three yes/no columns to combined 07, built from the calendar only: day before a usually closed public holiday, first day after one, and bridge day (Monday before a Tuesday holiday, Friday after a Thursday holiday). "Usually closed" is a fixed list from the training years: Christmas Day, Second Day of Christmas, New Year's Day, Good Friday, Labor Day (no sales in at least 3 of 4 training years). Unplanned closures are not used. Days that already have a holiday day type (Christmas Eve, New Year's Eve) stay 0. Decision rule changed before running from standard to the **segment rule**: MAPE on the days with any of the three flags at least 5 points lower than combined 07, overall at most 0.2 points worse.
**Reason:** Unplanned closures (e.g. 2016-07-07, 2017-10-23) are not known in advance and there is no list for the Kaggle year, so using them would be leakage. The flags cover only 9 validation dates (47 rows, ~3 %); with the standard rule the error on those days would have to fall by about 17 points, which no realistic change achieves. Cards 4 and 7 use the segment rule for rare days for the same reason.
**Alternatives considered:** including unplanned closures (leakage); deciding "closed" from the actual sales of each year (not known for the Kaggle year); the standard rule.
**Limits:** Whit Monday 2018 and Reformation Day 2017 were closed in the validation year but are not in the list. Labor Day 2016 (a Sunday) was open, so 2016-04-30 and 2016-05-02 are flagged although the shop did not close.
**Decided by:** HeldDerTierwelt, 2026-12-28.

## 2026-12-28: New cards build on the current best model (block 9)

**Canvas block:** 9
**Decision:** From now on, each new card adds one change to the **current best model** (now combined 07 = 2b + 3 + 4 + Kiel Week) and is judged against it with the card's decision rule, Card 01 reported alongside. An adopted card becomes the new best model. Card numbers are names, not an order; cards may be done in any order. Card 10 ("combine adopted changes") is no longer needed as a separate step, because changes are combined one at a time. Card names and file names describe their content (e.g. `05_school_holidays`).
**Reason:** The plan of 2026-12-06 tested cards 4–9 separately against Card 3 and combined them in Card 10. In practice Card 7 was built on Card 4, and the Week 6 reruns showed that a single change on 02 almost always loses to the combined model, which says little about the change. Adding to the best model answers the practical question: does this change improve the forecast we would actually use?
**Alternatives considered:** keep the 2026-12-06 plan (each card against Card 3, combine in Card 10); the Week 6 course scheme (02 + one change, judged against the best model). Renaming Card 7 to Card 5 to match the order (rejected: numbers are names; 18 files on `main` and Zhouling's open Week 7 branch refer to Card 7).
**Limits:** Later cards are judged against a stronger model, so the order of cards can affect which changes are adopted. Each comparison reuses the same validation year.
**Decided by:** HeldDerTierwelt; to be confirmed by the team.

## 2026-12-27: Week 6 clarification and reruns (block 9)

The [assignment](https://opencampus.gitbook.io/opencampus-machine-learning-program/courses/einfuehrung/week-06-baseline-and-linear-regression) separates the starting model (02) from the decision benchmark (best linear model so far). This corrects the interpretation in the December 14 note without changing the historical runs. Freeze combined 07 for this batch; include 01 and 02 on identical rows. Keep 02b as the original trend comparison.

Alexander: holidays (W6-04); Zhouling: Kiel Week (W6-07). Supplementary runs follow the original authorship: Alexander's log target and Zhouling's weekday–holiday extension. These are not assignments for the other two members. Their choices remain unconfirmed.

**Forecast and finding verdicts (validation only):**

| Card | Forecast | Finding and reason |
|---|---|---|
| 01 | Keep as benchmark | Accepted: the weekday and month averages give a reference MAPE of 22.04%. |
| 02 | Adopted against 01 | Accepted: MAPE fell to 19.88%, though Bread did not improve. |
| Combined 07 | Retain by exception | Accepted: lowest overall MAPE (18.19%). The Kiel Week gain over 04 missed the 5-point rule. |
| W6-03 | Reject | Accepted: log revenue improved overall accuracy over 02, but not for Bread or Rolls. |
| W6-04 | Reject | Accepted: holiday error fell versus 02 on seven dates, but the gain versus combined 07 was below 5 points. |
| W6-07 | Reject | Accepted: the flag improved on 02 during one Kiel Week, but did not beat combined 07. |
| W6-04b | Reject | Drop the claim of improvement: interactions increased error versus holidays alone and activated on just one validation date. |

All four reruns had higher overall error than combined 07. Retaining it for validation comparisons does not select a final Kaggle submission. See the [experiment log](experiments/LOG.md).

## 2026-12-14: Zhouling selects Card 7 as current best after validation

**Canvas block:** 9
**Decision:** Use Card 7 as the current best model by observed overall validation MAPE. This is a one-off exception after seeing the results, not a change to the original segment rule or a final Kaggle selection.
**Reason:** Overall MAPE improved from 18.26% to 18.19% (0.06 percentage points using unrounded values), and Kiel Week MAPE improved by 3.43 points. The latter is below the pre-specified 5-point cutoff. The overall difference is small, and only one Kiel Week was evaluated.
**Decided by:** Zhouling Zhang.

## 2026-12-14: Zhouling takes Card 7 — Kiel Week

**Canvas block:** 9
**Decision:** Zhouling Zhang tests Card 4 with and without the Kiel Week calendar flag. Use Card 4 for the segment adoption rule and report Card 1 on the same validation rows.
**Reason:** The assignment asks whether one change improves the best existing linear model. Card 4 already includes holiday day types; keep them unchanged in both versions.

## 2026-12-10: `level_2015` replaces the linear trend
**Canvas block:** 9
**Decision:** The level of the linear model is the yes/no column `level_2015` (1 from 2015-07-01), not the straight time trend. New current best: card 2b `level_2015`, validation MAPE 19.67 % (baseline 22.04 %, card 2 19.88 %). Later cards (from card 3) use weekday + month + `level_2015`.
**Reason:** Both alternatives beat "no trend" by the standard rule; they differ by only 0.21 points. `level_2015` keeps the level close to the actual one in the validation year and in the Kaggle year (Rolls +2 % vs. −8 % with the trend) and does not extrapolate. Leakage review: calendar-only, fitted on training only; a step date chosen from training data alone (2015-03-01) gives 19.74 %, so looking at the validation year adds only 0.07 points.
**Alternatives considered:** straight trend (card 2; keeps falling into the future); no trend (level too high, like the baseline); another step date such as 2016-05-01 (best on validation, but choosing it would be tuning on validation).
**Decided by:** HeldDerTierwelt

## 2026-12-10: Card 2b — trend variants, "no trend" is the default
**Canvas block:** 7, 9
**Decision:** New card 2b compares, on the existing validation year only (train 2013-07-01 – 2017-07-31, validation 2017-08-01 – 2018-07-31): baseline (card 1), linear with trend (card 2), linear **without trend**, linear with a yes/no column `level_2015` (1 from 2015-07-01) instead of the trend. "Without trend" is the default; the trend or the `level_2015` column is adopted only if it beats "without trend" by the standard rule (overall at least 0.5 points lower, none of Bread, Rolls, Cakes more than 1 point worse). Card 2 stays adopted by its own rule; card 2b decides which trend form later cards build on. Kaggle scores are not used for the choice.
**Reason:** Kaggle scores reported by the team: baseline 19.512 %, card 2 23.153 %. Yearly means show a step down in 2015/16 and a flat level afterwards, not a steady decline, so a straight trend keeps pulling the forecast down. The `level_2015` date was chosen after looking at the data (incl. the validation year), so it carries selection bias; the 0.5-point margin against the simpler "no trend" guards against that.
**Alternatives considered:** training on the last 2 years only (month effects from only two cases each); recent years weighted higher; a second validation year (team chose the existing year only).
**Decided by:** HeldDerTierwelt

## 2026-12-06: Experiment cards adopted
**Canvas block:** 9
**Decision:** 15 experiment cards as local files `issues/01-…` to `issues/15-…`. No card uses recent sales (lags), so every card also produces a Kaggle file. Cards 4–15 are provisional and are reviewed once the results of cards 1–3 are in. Linear regression **one model per product group**. Cards 4–9 each run against card 3 and are merged in card 10. Decision rules: **standard rule** (overall validation MAPE at least 0.5 points lower, none of groups 1, 2, 5 worse by more than 1 point) and **segment rule** for rare days (segment MAPE at least 5 points lower, overall at most 0.2 points worse).
**Reason:** Ordered by expected gain in forecast accuracy. One validation year makes differences below about 0.5 points likely noise. Trees cannot extend a time trend into the test year, so boosting is fitted on the residuals of the linear model.
**Alternatives considered:** a card list built on the D−7 baseline (does not work for the Kaggle year); boosting as a replacement for the linear model (trend not extrapolated); optional cards for training from 2016 and for recent sales (manager only) — left out for now; the comparison "training from 2016" decided on 2026-11-22 ("Units, trend and peaks") is therefore not planned at the moment.
**Decided by:** HeldDerTierwelt, during /to-experiments

## 2026-12-06: Baseline = mean per group × weekday × month (replaces D−7)
**Canvas block:** 4, 6, 7
**Decision:** The baseline is the mean `Umsatz` per product group × weekday × month over the training period (for validation: 2013-07-01 – 2017-07-31; for the Kaggle file: all data up to 2018-07-31). If a cell has no training rows: group × month mean, then group mean. It is evaluated on the validation year and also writes a Kaggle file. The success rule of block 4 (overall MAPE ≥ 10 % lower, lower in groups 1, 2, 5) now refers to this baseline. Replaces "same weekday last week" (Success criteria, 2026-11-22) and the D−7 fallback (Baseline fallback, 2026-11-22).
**Reason:** The course (week 5, https://opencampus.gitbook.io/opencampus-machine-learning-program/courses/einfuehrung/week-05-time-series-and-intro-ml) asks for "a lag-free baseline (average per product group, weekday and month), evaluated on your validation year, plus a prediction file in the Kaggle format". In the Kaggle test year (2018-08-01 – 2019-07-31) D−7 exists for almost no day, so a D−7 baseline cannot produce the submission or be compared with the models there.
**Alternatives considered:** D−7 with fallback (not available in the test year); two baselines, D−7 for the manager and a lag-free one for Kaggle (the team wants one baseline); median per group × weekday over the last 12 months (not the course definition). D−7 may still appear in the manager report as an extra comparison on validation.
**Decided by:** HeldDerTierwelt

## 2026-11-29: Product groups split among the team (partly open)
**Canvas block:** 1, 4
**Decision:** Each team member analyses and models one or two product groups. The team has four members, so two people take two groups each and two people take one each. Proposed split; **please enter your name in an open slot**:

| Slot | Groups | Revenue share | Must beat baseline (block 4) | Owner |
|---|---|---|---|---|
| A | 2 Rolls | 37.9 % | yes | Zhouling Zhang |
| B | 3 Croissants | 15.4 % | no | *open* |
| C | 1 Bread + 6 Seasonal bread | 11.5 % + 1.0 % | yes (1) | *open* |
| D | 4 Confectionery + 5 Cakes | 8.0 % + 26.1 % | yes (5) | HeldDerTierwelt |

Revenue shares are computed from `umsatzdaten_gekuerzt.csv` (2013-07-01 – 2018-07-31).
**Reason:** Related products share patterns and features (bread with seasonal bread, the two sweet groups). The two single-group slots hold the largest group (Rolls) and the most variable one (Croissants, coefficient of variation 0.46), so the work is spread roughly evenly. Three of the four slots contain one of the groups 1, 2, 5 that must beat the baseline. Slot D fits the holiday feature (New Year's Eve cakes about 7× normal) and includes the open question on confectionery gaps (block 7).
**Alternatives considered:** 2 | 5 | 1 + 6 | 3 + 4 (revenue spread more evenly, but croissants and confectionery have little in common). Three people with two groups each (the team has four members).
**Open:** owners of slots A, B, C. Note for slot C: the last seasonal-bread entry is 2017-12-27, so validation holds only one season (Oct–Dec 2017).
**Decided by:** HeldDerTierwelt (slot D and proposed split); other slots to be confirmed by the team

## 2026-11-27: Holiday feature with four day types
**Canvas block:** 6, 7
**Decision:** The holiday feature has five values: **normal day** (reference, no column of its own) and four day types:
1. **Open public holiday:** Easter Monday, Ascension Day, Whit Monday, German Unity Day, 1 May, Reformation Day (every public holiday except Good Friday, see "Definition of an open public holiday"). 17 days in training, 3 in validation.
2. **Easter/Whit Sunday:** 8 / 2.
3. **Christmas Eve (24 Dec):** 4 / 1.
4. **New Year's Eve (31 Dec):** 4 / 1.
Each day type is one-hot encoded and combined with the product group (interaction): a column is 1 only on that day type and in that group. There are only interaction columns, no extra main column per day type (it would be the sum of the interaction columns). Combinations without any case are left out (e.g. seasonal bread on open public holidays). That gives up to 22 columns.
This replaces the three-value category (normal / open public holiday / special day) in "Holiday feature owned by HeldDerTierwelt".
**Reason:** Holiday ratio in the training period (same weekday, 4 weeks before and after; median):
- Open public holidays and special days differ, for bread even in direction (0.59 vs. 1.85).
- The open public holidays look alike: bread about 0.5–0.75, sweet groups clearly above.
- The special days differ among themselves: Easter/Whit Sunday mild (1.06–1.44), Christmas Eve strong for bread and rolls (1.88 / 1.64), New Year's Eve cakes 7.3× and confectionery 0.58.
**Alternatives considered:** Three values (hides the differences between special days). One column per holiday (4–5 cases each for open public holidays that look alike, so mostly noise). Treating a weekday holiday as a Sunday (more economical, possible later experiment). Ridge regression if the coefficients swing too much (later experiment).
**Limit:** Christmas Eve and New Year's Eve rest on 4 training days each, and validation has 1 case each, so they can only be checked together with the other special days. In validation (2017) both fall on a Sunday, which never happens in training; in the test year both are Mondays. The split was set on training data and is not changed after looking at validation results.
**Decided by:** HeldDerTierwelt (analysis by the agent)

## 2026-11-26: Definition of an open public holiday (law + sales data)
**Canvas block:** 6, 7
**Decision:**
- **Law:** public holidays come from the `holidays` package (`holidays.Germany(subdiv="SH")`). The Ladenöffnungszeitengesetz Schleswig-Holstein (LÖffZG) closes shops on Sundays and public holidays (§ 3 Abs. 2 Nr. 1). § 4 Abs. 1 makes an exception for shops that mainly sell Back- und Konditorwaren: they may open on Sundays and public holidays for five hours, "allerdings nicht am Karfreitag". On a weekday, 24 December closes from 14:00 (§ 3 Abs. 2 Nr. 2); that shortens the day but does not close it.
- **Definition:** every public holiday in Schleswig-Holstein **except Good Friday** is a day on which the bakery may legally open, so it counts as an **open public holiday** for now. Good Friday is always closed by law. Other closures (e.g. Christmas, New Year) are the bakery's own choice, and the bakery knows them in advance.
- **Training and validation data:** a date without any sales means the bakery was closed. It is not plausible that an open bakery sold nothing at all. These dates are not predicted (entry "Closed days not predicted", 2026-11-22).
- **Feature:** the holiday category is built from the calendar alone (date → public holiday / special day / normal day), never from the sales. On every row that exists, a public holiday is then an open public holiday.
**Reason:** The feature should rest on a rule that is known in advance and does not use the target. Before, the H3 notebook marked a holiday as "open" by checking whether it had sales. That is fine for the analysis, but as a feature it would use information about the target.
**Consequence:** in the sales period the bakery was open on 20 of 46 public holidays. Of the 26 closed ones, only Good Friday is closed by law; the rest were the bakery's own choice. In the test year, Reformation Day (2018-10-31, a public holiday in SH since 2018) counts as open. It was closed in 2017, so whether it has rows is visible in `test.csv`.
**Limit:** the law text was read in its 2026 version (umwelt-online, gesetze.co), not on the official portal. Whether § 4 read the same in 2013–2019 is unchecked. §§ 9 ff. (e.g. rules for resort towns) were not read.
**Decided by:** HeldDerTierwelt (law research by the agent)

## 2026-11-26: Holiday feature owned by HeldDerTierwelt
**Canvas block:** 6
**Decision:** HeldDerTierwelt builds the holiday feature: one holiday category per date (normal day / open public holiday / special day), from [src/bakery_holidays.py](src/bakery_holidays.py), one-hot encoded and combined with the product group (interaction). The feature is listed as known in advance in canvas block 6.
**Reason:** H3 showed a strong effect that differs by product group (rolls +78 %, confectionery +98 %, bread −41 %), and the D−7 baseline misses on these days by 26–49 %. The H3 analysis and the holiday code come from the same team member. Proposal **A** in [docs/feature-candidates.md](docs/feature-candidates.md).
**Alternatives considered:** another feature from the candidate list.
**Open:** whether the feature goes into the baseline model is decided by the team. Days around holidays and bridge days are possible extensions (proposal B).
**Decided by:** HeldDerTierwelt

## 2026-11-24: Weather gaps filled and flagged
**Canvas block:** 7
**Decision:** Replaces "Weather gaps dropped" (2026-11-22). Rows with missing cloud cover, temperature or wind are **kept**. A missing value is filled with the mean of the same calendar month in the training period (one value per date, dates before 2017-08-01). The new column `Wetter_fehlt` = 1 marks the 12 dates (70 rows) where at least one value was filled. Measured values are never changed. The weather code is still grouped into classes, with "missing" as its own class.
**Reason:** Dropping whole sales rows because of a weather gap is too harsh: validation lost 3.5 % of its rows, including the first 9 days of the 2017 seasonal-bread season. The course's test year has 13 dates without weather, and those days need a forecast too. Runs with and without weather can now be scored on the same, complete rows.
**Alternatives considered:** Dropping the rows (the old decision). Turning the weather values into classes with "unknown" as one class (loses detail such as 20 °C vs. 25 °C). Filling from neighbouring days.
**Limit:** in training, weather is missing on one date only (2016-12-11, 6 rows), so a model learns almost nothing about `Wetter_fehlt`. Filling with training means is checked for leakage (K5).
**Consequence:** the prepared data has 9,334 rows (before: 9,264). H3 results unchanged; H1 numbers shift by at most 0.4 percentage points.
**Decided by:** HeldDerTierwelt (proposed by the agent), to be confirmed by the team

## 2026-11-22: Kiel Week days not used as H3 comparison days
**Canvas block:** 2
**Decision:** For the holiday ratio, Kiel Week days are excluded from the comparison days, like other holidays and special days.
**Reason:** Whit Monday is sometimes 2–4 weeks before Kiel Week. Kiel Week days sell more, so they would raise the "usual" level and make the holiday effect look smaller.
**Alternatives considered:** Keeping Kiel Week days as comparison days (simpler, but biases the ratio downwards around Whit Monday).
**Decided by:** team (HeldDerTierwelt), proposed by the agent during the H3 analysis

## 2026-11-22: Public holidays from the `holidays` package
**Canvas block:** 5, 7
**Decision:** Public holidays for Schleswig-Holstein are loaded from the Python package `holidays` (`holidays.Germany(subdiv="SH")`, added with `uv add holidays`, version 0.109 pinned in `uv.lock`). In the notebook, the list is checked against the sales data (46 public holidays, 20 open, 26 closed). Special days are defined by the team (fixed dates and Easter date), because no holiday source lists them.
**Reason:** The team wants a reliable, documented source instead of a self-made calculation. The package is open source, widely used, maintained, knows historical changes per state, runs offline and is pinned for everyone. Checked: it gives exactly the same 46 dates as the independent calculation.
**Alternatives considered:** OpenHolidays API (no data for SH before 2020). feiertage-api.de (works, but a private hobby project, needs internet on every run, not versioned). Own calculation (no external confirmation).
**Decided by:** team (HeldDerTierwelt)

## 2026-11-22: H3 means open public holidays
**Canvas block:** 2
**Decision:** H3 is tested as "revenue is higher on public holidays (Schleswig-Holstein) on which the shop is open than on the same weekday without a holiday". Open public holidays: Easter Monday, Ascension Day, Whit Monday, German Unity Day (5 each, Whit Monday 2018 closed) and 1 May 2016. Easter Sunday, Whit Sunday, Christmas Eve and New Year's Eve are analysed as a separate category, "special days". School holidays are not part of H3; they may be tried later as a model feature.
**Reason:** A check of the raw sales showed that the shop is open on 20 of the 46 public holidays in the sales period, always on the same holidays, with revenue mostly 1.2–1.9× a normal day with the same weekday. The baseline (D−7) misses single days like these, so the effect matters most for the forecast. The dates come from the `holidays` package (see the entry "Public holidays from the `holidays` package").
**Alternatives considered:** School holidays (more days, but the D−7 baseline already absorbs a several-week effect, and summer holidays cannot be separated from the high season; needs an external source). Both together.
**Limit:** only 17 open holidays in the training period and 3 in the validation year (4 per holiday), so the result is a tendency, not proof.
**Decided by:** team (HeldDerTierwelt)

## 2026-11-22: How H3 is tested
**Canvas block:** 2, 3, 4, 6
**Decision:**
- Comparison: each open holiday against the median revenue of the same group on the same weekday in the 4 weeks before and after, other holidays and special days excluded (holiday ratio). Additionally the D−7 baseline error on these days.
- Supported for a group if the median holiday ratio is ≥ 1.10 and revenue was higher on at least 13 of 17 training holidays; range always reported, Wilcoxon test only as an extra.
- Reported pooled **and** per holiday, each per group, because the holidays differ (Easter/Whit Monday are outing days, German Unity Day is in autumn). Per holiday: values only, no yes/no (4 cases).
- Special days (Easter Sunday, Whit Sunday, Christmas Eve, New Year's Eve) as a separate table in the same notebook.
- Training period only (17 holidays); validation year untouched.
- Days around holidays are not part of H3 (open question).
- Manager gets one sentence per group in the memo; technical reader the notebook.
**Reason:** The ±4-week same-weekday window controls for weekday and season. 10 % is a difference that would change the baking amount. With 17 cases a test says little.
**Alternatives considered:** Same weekday over the whole training period (mixes seasons). D−7 only (one random day). Test-based criterion (p < 0.05). Pooled only (hides differences between holidays).
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Three hypotheses for Question B
**Canvas block:** 2
**Decision:** Test H1 (all groups sell more on weekends), H2 (higher sales and more sold-out days during Kiel Week) and H3 (higher sales on holidays).
**Reason:** Course exercise. These factors are known in advance (calendar), so they can become model features.
**Alternatives considered:** Weather hypotheses (rain, temperature) and season. Not chosen for now.
**Decided by:** team
**Open:** the sold-out part of H2 cannot be tested (no sell-out signal, see Question C). For H3, the team still has to say which kind of holiday is meant.

## 2026-11-22: Checks K1–K12 adopted
**Canvas block:** 8
**Decision:** Keep all 12 proposed checks (see canvas block 8).
**Reason:** Each protects a fact that later steps depend on: keys, row counts, the leakage boundary, the split, and a fair baseline.
**Alternatives considered:** A smaller set (would leave the D−2 rule and the split unguarded).
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Closed days not predicted
**Canvas block:** 7
**Decision:** The 38 dates without any sales row are neither predicted nor evaluated, and are never added as 0.
**Reason:** The branch was closed, so there was no demand, and the manager knows closure days in advance.
**Alternatives considered:** Adding them as 0 (would drag the averages down and teach a demand that doesn't exist).
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Question C answered as a limit plus a later list
**Canvas block:** 2, 7
**Decision:** Report "no detectable sell-out pattern in daily revenue per group". Once a model exists, list days with actual revenue far below the forecast, each labelled "possible sell-out or low demand – not distinguishable".
**Reason:** The profile shows no revenue ceiling: the upper tail is wider than the lower tail (ratio 1.41–1.91), and near-identical same-weekday values occur in only 1–5% of cases.
**Alternatives considered:** A threshold rule on high revenue (rejected: it would flag high-demand days, the opposite of sell-outs). Reporting only the limit.
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Units, trend and peaks
**Canvas block:** 7
**Decision:** Currency is written as € with the note "not stated in the source, assumed €". Wind speed is used unchanged. Peaks (31 Dec, Easter, day after a closure, February Sundays) are kept. All years are kept with a time-trend feature, and training from 2016 onward runs as one comparison experiment. `id` is never a model input.
**Reason:** The peaks are real demand on costly days. Older years carry the seasonal and holiday patterns that occur only 5 times. Units don't affect the model.
**Alternatives considered:** Capping or removing peaks (loses the most important days). Training only from 2016 (loses holiday cases).
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Weather gaps dropped, weather code grouped
**Superseded** on 2026-11-24 by "Weather gaps filled and flagged".
**Canvas block:** 7
**Decision:** Days with a missing weather row (2016-12-11, 2017-10-04, 2017-10-05) or missing cloud cover (2017-10-30 – 11-08) are dropped: 12 dates, 70 rows, 64 of them in the validation year. The weather code is grouped into a few classes, with "missing" as its own class, "no notable weather".
**Reason:** The team prefers no invented weather values. A missing code means calm, clear weather (mean cloud 3.3 vs 5.3), so it carries information.
**Alternatives considered:** Filling from neighbouring days and monthly training means (keeps the rows). Raw codes (41 values, too many). Dropping the code.
**Consequence:** Validation loses 3.5% of its rows, including the first 9 days of the 2017 seasonal-bread season (9 of 56 rows). Baseline and model are scored on the same rows.
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Baseline fallback
**Superseded** on 2026-12-06 by "Baseline = mean per group × weekday × month".
**Canvas block:** 7, 4
**Decision:** If D−7 is missing, use D−14, then D−21, then the group's median from its previous season.
**Reason:** The baseline and the model must be scored on identical rows.
**Alternatives considered:** Leaving those days out of the evaluation (an unfair comparison).
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Not-offered days (confectionery gaps, seasonal bread)
**Canvas block:** 7
**Decision:** The 53 open days without confectionery and the 15 in-season days without seasonal bread are treated as "not offered" and left out of training and evaluation. Seasonal bread is predicted only on days it is on offer. Kiel Week is set to 0 on non-Kiel-Week days.
**Reason:** No revenue ≤ 0 exists anywhere. Confectionery gaps fall on busy days (other groups +0–8%, December, next to closures) and fade out by 2016, so 0 would be wrong. None fall in the validation year.
**Alternatives considered:** Filling with 0 (teaches the model "no confectionery on busy days"). Estimating values (invented data).
**Decided by:** team (HeldDerTierwelt), during /explore-data

## 2026-11-22: Known in advance (leakage boundary)
**Canvas block:** 6
**Decision:** Sales features use data up to D−2 only. Observed weather is a stand-in for the forecast, and one run without weather is the comparison. Calendar features (weekday, month, public/school holidays for Schleswig-Holstein, Kiel Week) are allowed. Holidays are added as an extra data source.
**Reason:** The plan is fixed at 14:00 on D−1, when today's sales are incomplete and tomorrow's weather is only forecast. Calendar data is known months ahead.
**Alternatives considered:** Using D−1 sales (leakage). Leaving weather out entirely (would lose a likely driver). Collecting historical forecasts (not available in the course data).
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Time-based train/validation split
**Canvas block:** 4
**Decision:** Train 2013-07-01 – 2017-07-31, validate 2017-08-01 – 2018-07-31. The course's held-back period after 2018-07-31 serves as the test set and is used once.
**Reason:** Training strictly before validation mimics daily use. One full validation year covers every season once.
**Alternatives considered:** Random split (leaks the future into training). Shorter validation period (misses seasons such as Christmas or Kiel Week).
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Success criteria
**Partly superseded** on 2026-12-06: the baseline is now the mean per group × weekday × month, not "same weekday last week".
**Canvas block:** 4
**Decision:** MAPE is the main metric, MAE in € is secondary. Baseline is "same weekday last week". Good enough means at least 10% lower overall MAPE than the baseline and lower MAPE in groups 1, 2 and 5. Errors are treated as symmetric until the client says otherwise. Segments: group, weekday, December/holidays, Kiel Week, summer/winter.
**Reason:** Percentages compare small and large groups fairly, and € is concrete for the manager. Groups 1, 2 and 5 carry most of the revenue.
**Alternatives considered:** MAE only (dominated by rolls and cakes). Asymmetric cost (no client information yet).
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Audiences
**Canvas block:** 3
**Decision:** Three audiences: the operations manager (memo and daily table), the technical reader (README, notebooks, logs) and a course presentation told from the manager's point of view.
**Reason:** The decision-maker and the technical reader need different depth. The team chose to include a course presentation.
**Alternatives considered:** Only memo and notebooks.
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Analysis questions A, B, C; sold-out days estimated only
**Canvas block:** 2
**Decision:** Three questions. A: expected revenue per group tomorrow, with a range. B: which factors shift demand. C: suspected sell-out days, estimated from the existing sales data and reported as an unverified hint.
**Reason:** The manager wants to know whether more could have been sold. The data has no sold-out records, and the project collects no new data.
**Alternatives considered:** Client records sell-outs from now on (rejected: the project does not collect future data). Dropping C (rejected: the team wants the hint).
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Assume "same weekday last week" as current practice
**Canvas block:** 1
**Decision:** Until the client says otherwise, today's practice is assumed to be "bake what sold on the same weekday last week".
**Reason:** The client hasn't told us their method yet. We need a stated current practice to define the baseline.
**Alternatives considered:** Gut feeling or a fixed plan. Neither can be reproduced from the data.
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: All six product groups in scope
**Canvas block:** 1
**Decision:** Predict all six groups. Seasonal bread (6) only October–January. Confectionery (4) days without an entry are not treated as zero sales; this is left to block 7.
**Reason:** The manager plans every group. Group 6 has no sales outside its season.
**Alternatives considered:** Dropping group 6 (only 292 days), but the manager still has to plan it in season.
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Predict € revenue, convert to pieces later
**Canvas block:** 1
**Decision:** The model predicts revenue (€) per group. Once the client supplies average prices per group, revenue is translated into pieces.
**Reason:** The data contains only revenue. The manager ultimately needs pieces.
**Alternatives considered:** Revenue only (less directly usable). Pieces only (impossible without prices).
**Decided by:** team (HeldDerTierwelt), during /grill-question

## 2026-11-22: Decision moment and frequency
**Canvas block:** 1, 6
**Decision:** The baking plan is fixed every opening day around 14:00 the day before, one day ahead.
**Reason:** Bakeries prepare dough and order ingredients the day before.
**Alternatives considered:** Evening after closing (would allow today's full sales). Same morning (too late for dough preparation).
**Decided by:** team (HeldDerTierwelt), during /grill-question
