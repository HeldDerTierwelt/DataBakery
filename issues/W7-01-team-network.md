# W7-01 — Shared bakery neural network

**Approved for provisional local training by Zhouling, 2026-12-27.** [Week 7 brief](https://opencampus.gitbook.io/opencampus-machine-learning-program/courses/einfuehrung/week-07-overfitting-and-evaluation) · [Analysis plan](plan-databakery.md) · [Previous results](../experiments/LOG.md)

## Hypothesis
Sharing information across products may help a small network learn how weekday and
holiday effects differ by product. Can it beat both the usual sales forecast
(Card 01, 22.042% MAPE) and combined Card 07 (18.193%)?

## Change
Replace the six separate linear fits with one Keras network. Keep the same
information: product group, weekday, month, level_2015, holiday day type and
Kiel Week. One-hot encode categories; keep binary flags. No sales history.
Leave weather, school holidays and adjacent days for separate comparisons.
Unlike Card 07's log target, use standardised euro revenue. This compares
forecasting approaches, not the effect of architecture alone.

Fit target mean and standard deviation on 2013-07-01 through 2017-07-31 only.
Use BatchNormalization → 16 ReLU → 16 ReLU → one linear output. Adam 0.001,
MSE, batch 32, at most 300 epochs. Monitor validation loss, patience 20,
restore best weights. Convert predictions back to euros before scoring.

## Decision rule
Use the same 1,841 validation rows (2017-08-01 through 2018-07-31).
Report mean MAPE and range across seeds overall and by group, plus euro MAE
and the canvas segments. Use unrounded scores. Adopt over Card 07 only if:

- Overall mean MAPE improves by at least 0.5 percentage points AND the gain
  exceeds the network's seed range (highest minus lowest overall MAPE).
- Mean MAPE for Bread, Rolls and Cakes each worsens by at most 1 point vs 07.

Separately report whether the canvas manager threshold is met: ≥10% relative
improvement vs 01 overall and lower errors for Bread, Rolls and Cakes vs 01.
Log forecast (adopt/reject) and finding (accept/redo/drop) separately.

## Budget and search
Six runs total for this card: one short diagnostic fit, one deliberate
32-row overfit, three full fits (42, 123, 2026), one spare for a failed run.
Count all starts; stop at the cap. No tuning or picking the best seed.
Log configuration, seed, data version, commit, epoch losses, runtime and scores.
Individual cards start from a frozen copy and have separate budgets.

## Checks and outputs
- Run existing checks. Verify unique date/group keys, aligned inputs and labels,
  unchanged training transformations when validation targets change, and
  target scaling round-trip. Check feature names against the list above.
- Show one batch and the initial loss against a mean predictor (MSE 1 on
  standardised training targets). Investigate implausible loss or failure
  to memorise one batch before full training.
- Plot both losses for each seed, mark best epoch and describe fit. Verify
  finite euro predictions and recompute scores on matching benchmark keys.
- Keep notebook, helpers, run records and predictions together under
  `3_Model/W7-01-team-network/`. Check Kaggle header `id,umsatz`, exact ID
  coverage and order. Agree submission method before export. Do not select
  models using the leaderboard. Record submission score separately.

## Blocked by
Cards 01 and 07 completed. Use the spare for a deterministic diagnostic replay.
Before submission, reconcile the canvas's one-time test policy with the
course's team and best-network submissions. No dependency on Cards 05, 06 or 09.

## Result and reproduction
Validation complete: reject for forecasting, retain for tuning. See the
[executed notebook](../3_Model/W7-01-team-network/team_network.ipynb) and
[log](../experiments/LOG.md). All six starts spent. To replay without training,
run the notebook or use the following from the repository root:

```sh
uv run --frozen python 3_Model/W7-01-team-network/verify_weights.py
uv run --frozen python 3_Model/W7-01-team-network/evaluate.py
```

For a separately budgeted reproduction, use a fresh copy of the card without
the results directory. Run `uv run --frozen python train.py debug` from that
copy, inspect the diagnostics, then run `uv run --frozen python train.py train`.
Do not overwrite the recorded evidence. Local export uses the saved weights,
not a refit, and requires an explicit aggregation choice.
