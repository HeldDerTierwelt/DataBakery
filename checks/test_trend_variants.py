"""Card 2b: trend variants of the linear model (K11 and K22 per variant, K23 for
the `level_2015` column). Run all checks with:  uv run pytest checks
"""

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

BASE_FEATURES = [f for f in inv.LINEAR_FEATURES if f != "trend"]
EXPECTED = {"linear": BASE_FEATURES + ["trend"], "none": BASE_FEATURES, "step_2015": BASE_FEATURES + ["level_2015"]}


@pytest.fixture(scope="session")
def prepared(joined) -> pd.DataFrame:
    return prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))


@pytest.fixture(scope="session")
def kaggle_test() -> pd.DataFrame:
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip(f"Kaggle test file missing: put it at {bl.KAGGLE_TEST_FILE}")
    return bl.load_kaggle_test()


@pytest.mark.parametrize("trend", list(EXPECTED))
def test_k11_model_inputs_per_variant(prepared, trend):
    models, _ = lin.validation_run(prepared, trend=trend)
    inv.check_model_inputs(models, EXPECTED[trend])


@pytest.mark.parametrize("trend", list(EXPECTED))
def test_k9_training_only_per_variant(prepared, trend):
    inv.check_model_training_only(lambda d: lin.validation_run(d, trend=trend), prepared)


def test_k23_level_step(prepared):
    train, _ = prep.split(prepared)
    inv.check_level_step(lambda r: lin.make_features(r, trend="step_2015"), train)


@pytest.mark.parametrize("trend", list(EXPECTED))
def test_k22_test_level_plausible_per_variant(sales, kaggle_test, trend):
    inv.check_test_level(lin.test_predictions(sales, kaggle_test, trend=trend), sales)


@pytest.mark.parametrize("trend", list(EXPECTED))
def test_k17_submission_file_per_variant(sales, kaggle_test, trend, tmp_path):
    path = tmp_path / "submission.csv"
    lin.write_submission(lin.test_predictions(sales, kaggle_test, trend=trend), path)
    inv.check_submission(path, kaggle_test)
