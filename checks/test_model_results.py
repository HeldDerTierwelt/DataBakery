"""Known results and saved files of the model cards (K10d, K25).
Run all checks with:  uv run pytest checks

K10d: each card's validation MAPE equals the value recorded in experiments/LOG.md,
      so a change in shared code cannot silently change an earlier result.
K25:  each saved Kaggle file in 3_Model/output/card_*/ has the Kaggle format (K17)
      and equals what the current code produces (no stale file).
"""

from pathlib import Path

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

OUTPUT = Path(__file__).resolve().parent.parent / "3_Model" / "output"


@pytest.fixture(scope="session")
def prepared(joined) -> pd.DataFrame:
    return prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))


@pytest.fixture(scope="session")
def kaggle_test() -> pd.DataFrame:
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip(f"Kaggle test file missing: put it at {bl.KAGGLE_TEST_FILE}")
    return bl.load_kaggle_test()


@pytest.mark.parametrize("name", list(inv.MODEL_RUNS))
def test_k10d_model_mape_logged(prepared, name):
    _, pred = lin.validation_run(prepared, **inv.MODEL_RUNS[name]["settings"])
    inv.check_model_mape_logged(name, bl.mape(pred["Umsatz"], pred["pred"]))


@pytest.mark.parametrize("name", list(inv.MODEL_RUNS))
def test_k25_saved_submission_current(sales, kaggle_test, name):
    run = inv.MODEL_RUNS[name]
    fresh = lin.test_predictions(sales, kaggle_test, **run["settings"])
    inv.check_saved_submission(OUTPUT / run["submission"], fresh, kaggle_test)
