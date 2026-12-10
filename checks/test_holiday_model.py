"""Card 4: holiday day types in the card-3 model (K11 per group, K26, and
K9, K12, K17, K22, K24 on the new model). Run all checks with:  uv run pytest checks
"""

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_holidays as hol
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

BASE = [f for f in inv.LINEAR_FEATURES if f != "trend"] + ["level_2015"]
SETTINGS = dict(trend="step_2015", log_target=True, holidays=True)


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


@pytest.mark.parametrize("group", [1, 2, 3, 4, 5, 6])
def test_k11_model_inputs_per_group(run, group):
    inv.check_model_inputs({group: run[0][group]}, BASE + inv.HOLIDAY_COLUMNS_PER_GROUP[group])


def test_k9_training_only(prepared):
    inv.check_model_training_only(lambda d: lin.validation_run(d, **SETTINGS), prepared)


def test_k12_weekday_order(run):
    inv.check_weekday_order(bl.metric_table(run[1], forecast="pred"))


def test_k24_forecast_scale(prepared, run):
    inv.check_forecast_scale(run[1], prep.split(prepared)[0])


def test_k26_test_year_day_types(kaggle_test):
    inv.check_test_year_day_types(hol.day_type, kaggle_test)


def test_k22_k24_test_forecast(sales, kaggle_test):
    pred = lin.test_predictions(sales, kaggle_test, **SETTINGS)
    inv.check_test_level(pred, sales)
    inv.check_forecast_scale(pred, sales)


def test_k17_submission_file(sales, kaggle_test, tmp_path):
    path = tmp_path / "submission.csv"
    lin.write_submission(lin.test_predictions(sales, kaggle_test, **SETTINGS), path)
    inv.check_submission(path, kaggle_test)
