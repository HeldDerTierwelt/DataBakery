# Card 15: Final run and Kaggle submission

**Labels:** experiment, ready-for-agent · **Stage:** `3_Model`

## Hypothesis
None. The chosen model is retrained once on all labelled data and gives the final estimate.

## Change
Retrain the chosen model (incl. range) on training + validation (2013-07-01 – 2018-07-31), write the Kaggle file once, submit it, and record the score. List validation days with revenue far below the forecast as "possible sell-out or low demand – not distinguishable" (question C; threshold set by the team before the list is made).

## Decision rule
Done when the submission passes K17 and K18 and the score is logged. No decision is taken after looking at the test result.

## Checks
Must stay green: all previous. K17, K18, K22 on the final file.

## Blocked by
Card 14.
