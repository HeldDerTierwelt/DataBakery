# Card 5: School holidays Schleswig-Holstein — Alexander Goy

**Labels:** experiment · **Stage:** `3_Model` · **Status:** run; not adopted under the standard rule (overall +0.01 points vs. combined 07)

**Notebook:** [05_school_holidays.ipynb](../3_Model/05_school_holidays.ipynb)

## Hypothesis
Kiel draws tourists in summer, and families are off during school holidays. This shifts demand beyond what the month explains, especially for rolls and croissants. The data does not contain this information yet.

## Change
Add one yes/no column `school_holiday` (Schleswig-Holstein) to the current best model, combined 07 (DECISIONS 2026-12-28: new cards build on the current best model). Everything else stays unchanged. A day counts from the first to the last holiday day, weekends included; the bridge day after Ascension counts too. Movable holiday days chosen by each school are not published and not included. One column, not one per holiday type: with four training years, four columns × six groups would be weakly estimated (decided before running).
New data source: official KMK holiday tables 2012/13 – 2018/19 in `data/school_holidays_sh.csv`; listed in AGENTS.md under "Additional data sources".

## Decision rule
**Standard rule:** adopt if overall validation MAPE falls by at least 0.5 percentage points compared with combined 07, and none of groups 1 Bread, 2 Rolls, 5 Cakes gets worse by more than 1 point. Card 1 is reported alongside.

## Checks
Must stay green: all previous. Adds **K21** ([checks/test_school_holidays.py](../checks/test_school_holidays.py)): school holiday dates 2012/13 – 2018/19 complete (every year has autumn, Christmas, Easter, summer and the Ascension bridge day; no overlaps; covers sales period and Kaggle year); compared with the KMK tables for 2017/18 and 2018/19, holiday days counted by hand (validation year 102, Kaggle year 99) and boundary days; the feature depends on the date only. Plus K11, K9, K10d and K17/K25 for the model and its Kaggle file.

## Blocked by
Card 7 (current best model).

All cards: no feature uses recent sales (no lags), so every card also writes a Kaggle-format file. Evaluation always on the validation year 2017-08-01 – 2018-07-31; results per group and segment (weekdays Mon→Sun) and an entry in `experiments/LOG.md`.

## Result

Overall MAPE 18.204 % vs. 18.193 % for combined 07 (+0.011 points); Card 1: 22.042 %. Bread and Rolls slightly better, Croissants and Cakes slightly worse; guardrail passed. On the 490 school-holiday rows the error rose from 19.07 % to 19.76 %, on the other rows it fell from 17.87 % to 17.64 %. **Forecast: reject, keep combined 07.** Finding: recommend accept, pending team review. See the [experiment log](../experiments/LOG.md).
