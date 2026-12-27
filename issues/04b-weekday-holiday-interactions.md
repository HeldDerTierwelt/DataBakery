# Card 4b: Product group × weekday × holiday (H4)

**Labels:** experiment · **Stage:** `3_Model` · **Status:** run; not adopted under the standard rule

**Notebook:** [04b_weekday_holiday_interactions.ipynb](../3_Model/04b_weekday_holiday_interactions.ipynb)

> Historical combined experiment. For the separate Week 6 run starting from Card 02, see [W6-04b](W6-Zhouling-weekday-holidays.md).

## Hypothesis

H4 asks whether any holiday day type × weekday combination has higher revenue for all six product groups than nearby non-holiday dates on the same weekday. The [training-only H4 analysis](../1_DatasetCharacteristics/Zhouling-weekday-holiday.ipynb) found none: only two combinations had comparisons for all six groups. The forecast question is separate: can weekday-specific holiday adjustments improve accuracy even if some groups have lower revenue?

## Change

Compare [Card 7](07-kiel-week.md) with the same model plus weekday × holiday day-type indicators within each product-group regression. Keep Card 7's existing weekday, holiday and other inputs. Use calendar day types from [Card 4](04-holidays.md), not school holidays. Follow the [feature notebook](../0_DataPreparation/zhouling-weekday-holiday.ipynb): select observed combinations and one reference weekday per group and holiday type using training rows only. Unseen combinations get no extra adjustment. The historical matched-revenue comparisons are not model inputs.

## Decision rule

**Standard rule (set before running):** adopt if overall validation MAPE falls by at least 0.5 percentage points versus Card 7 and none of Bread, Rolls or Cakes worsens by more than 1 point. Compare on identical validation rows (2017-08-01 to 2018-07-31). Report overall and per-group MAPE and MAE versus Card 7 and the original [Card 1 baseline](01-baseline.md). Also report the holiday segment and the number of dates with an active interaction; sparse segment results are descriptive. Keep Kaggle scores out of the decision.

## Checks

Verify that only the correct binary flags activate on known date–group examples, ordinary and unseen cells have no active flag, and validation changes cannot alter the fitted interaction columns. Features are built in place from the calendar at fit and prediction time rather than merged from a saved CSV. Both models scored the same date–group keys.

## Result

Overall MAPE rose from 18.19% to 18.26% (+0.07 percentage points), missing the required improvement. The priority-group guardrail passed. The interaction activated on five rows from one validation date, so this run does not establish how the feature would perform across holiday years. Retain Card 7; see the [experiment log](../experiments/LOG.md).
