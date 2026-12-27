# W7-02 — Zhouling: does weather add information beyond the calendar?

## Hypothesis
Temperature may explain differences between otherwise similar days. Observations
are a proxy for tomorrow's forecast, so any gain is optimistic, not an estimate
of the value of real forecasts.

## Change
Start with a frozen copy of [W7-01](W7-01-team-network.md). Compare the same
network without weather and with temperature. No change to network, scaling of
sales, early stopping or dates. No wind input or code grouping by default.
Second variant: temperature + cloud cover + the
existing weather-gap indicator. Do not change the separate linear Card 06.

## Decision rule (approved 2026-12-27)
Compare unrounded mean validation MAPE against the local reference over seeds
42, 123 and 2026. Require ≥0.5 points improvement, greater than both seed
ranges, and no loss over 1 point each for Bread, Rolls and Cakes. Also show
01 and 07; an improvement over the shared network does not replace 07.
No leaderboard selection. At most 15 starts including two short deterministic
diagnostics and one 32-row memorisation test on temperature; three reference
fits and three fits per input variant. No hyperparameter search.

## Checks
Use the W7-01 checks plus K5: left-join on date without duplicating sales,
fit monthly means once per training date, preserve measurements, flag 70
rows on 12 dates (64 validation rows), verify training inputs are independent
of future measurements. Match all 1,841 validation rows, including missing
weather. Report raw euro errors and seed spread overall and by segment.
Require K17 before local export. Never upload.

## Blocked by
W7-01 validation complete. Zhouling confirmed the feature set and decision rule.
Weather code classes require a separate team decision if used.

## Result and replay
Neither variant passed. [Executed notebook](../3_Model/W7-02-Zhouling-weather/Zhouling-weather.ipynb)
replays the comparison without fitting. From the card folder, run
`uv run --frozen python verify_export.py` to reproduce validation predictions
and check local exports with the local Kaggle test file. No upload.
For a separately budgeted reproduction use a fresh copy without results,
then run `uv run --frozen python train.py debug`, inspect diagnostics,
run `uv run --frozen python train.py train`, then run the notebook.
