"""Card 2: linear regression per product group (checks K9, K11, K22, plus K10c,
K12, K17, K18 on the model's output). Run all checks with:  uv run pytest checks
"""

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv


@pytest.fixture(scope="session")
def prepared(joined) -> pd.DataFrame:
    return prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))


@pytest.fixture(scope="session")
def run(prepared):
    return lin.validation_run(prepared)


@pytest.fixture(scope="session")
def kaggle_test() -> pd.DataFrame:
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip(f"Kaggle test file missing: put it at {bl.KAGGLE_TEST_FILE}")
    return bl.load_kaggle_test()


def test_k11_model_inputs(run):
    inv.check_model_inputs(run[0], inv.LINEAR_FEATURES)


def test_k11_model_inputs_without_weekday(prepared):
    models, _ = lin.validation_run(prepared, weekday=False)
    inv.check_model_inputs(models, [f for f in inv.LINEAR_FEATURES if not f.startswith("weekday_")])


def test_k9_training_only(prepared):
    inv.check_model_training_only(lin.validation_run, prepared)


def test_k10c_metrics_reproducible(run, sales, tmp_path):
    pred = run[1]
    path = tmp_path / "pred.csv"
    pred.to_csv(path, index=False)
    saved = pd.read_csv(path, parse_dates=["Datum"]).rename(columns={"pred": "baseline"})
    validation = sales.loc[sales["Datum"].between(inv.VAL_FIRST, inv.VAL_LAST)]
    inv.check_metrics_reproducible(bl.metric_table(pred, forecast="pred"), saved, validation)


def test_k12_weekday_order(run):
    inv.check_weekday_order(bl.metric_table(run[1], forecast="pred"))


def test_k17_submission_file(sales, kaggle_test, tmp_path):
    path = tmp_path / "submission.csv"
    lin.write_submission(lin.test_predictions(sales, kaggle_test), path)
    inv.check_submission(path, kaggle_test)


def test_k18_test_forecast_uses_history_only(sales, kaggle_test):
    inv.check_test_predictions_use_history_only(lin.test_predictions, sales, kaggle_test, forecast="pred")


def test_k22_test_level_plausible(sales, kaggle_test):
    inv.check_test_level(lin.test_predictions(sales, kaggle_test), sales)
