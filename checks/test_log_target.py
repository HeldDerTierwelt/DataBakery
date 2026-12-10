"""Card 3: log target on top of card 2b (weekday, month, `level_2015`).
K24 (forecasts on the € scale) plus K9, K11, K17, K22 for the log model.
Run all checks with:  uv run pytest checks
"""

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

FEATURES = [f for f in inv.LINEAR_FEATURES if f != "trend"] + ["level_2015"]
SETTINGS = dict(trend="step_2015", log_target=True)


@pytest.fixture(scope="session")
def prepared(joined) -> pd.DataFrame:
    return prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))


@pytest.fixture(scope="session")
def run(prepared):
    return lin.validation_run(prepared, **SETTINGS)


@pytest.fixture(scope="session")
def kaggle_test() -> pd.DataFrame:
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip(f"Kaggle test file missing: put it at {bl.KAGGLE_TEST_FILE}")
    return bl.load_kaggle_test()


def test_k24_forecast_scale(prepared, run):
    train, _ = prep.split(prepared)
    inv.check_forecast_scale(run[1], train)


def test_k11_model_inputs(run):
    inv.check_model_inputs(run[0], FEATURES)


def test_k9_training_only(prepared):
    inv.check_model_training_only(lambda d: lin.validation_run(d, **SETTINGS), prepared)


def test_k12_weekday_order(run):
    inv.check_weekday_order(bl.metric_table(run[1], forecast="pred"))


def test_k22_test_level_plausible(sales, kaggle_test):
    inv.check_test_level(lin.test_predictions(sales, kaggle_test, **SETTINGS), sales)


def test_k24_test_forecast_scale(sales, kaggle_test):
    inv.check_forecast_scale(lin.test_predictions(sales, kaggle_test, **SETTINGS), sales)


def test_k17_submission_file(sales, kaggle_test, tmp_path):
    path = tmp_path / "submission.csv"
    lin.write_submission(lin.test_predictions(sales, kaggle_test, **SETTINGS), path)
    inv.check_submission(path, kaggle_test)
