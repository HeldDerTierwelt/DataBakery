"""Card 1: the end-to-end baseline (checks K6b, K8, K10, K10b, K10c, K12, K17, K18).

Baseline: mean revenue per product group x weekday x month over the training
period (DECISIONS 2026-12-06). Run all checks with:  uv run pytest checks
"""

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_prep as prep
import invariants as inv


@pytest.fixture(scope="session")
def prepared(joined) -> pd.DataFrame:
    return prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))


@pytest.fixture(scope="session")
def split_data(prepared):
    return prep.split(prepared)


@pytest.fixture(scope="session")
def val_pred(prepared):
    return bl.validation_predictions(prepared)


def test_k6b_split_dates(split_data):
    inv.check_split_dates(*split_data)


def test_k8_no_added_rows(split_data, sales):
    train, val = split_data
    inv.check_no_added_rows(train, sales, validation=False)
    inv.check_no_added_rows(val, sales, validation=True)


def test_k10_baseline_covers_validation(val_pred, split_data):
    inv.check_baseline_predictions(val_pred, split_data[1])


def test_k10_baseline_uses_training_only(prepared):
    inv.check_baseline_training_only(bl.validation_predictions, prepared)


def test_k10_baseline_mape_matches_log(val_pred):
    inv.check_baseline_mape_logged(bl.mape(val_pred["Umsatz"], val_pred["baseline"]))


def test_k10b_fixed_rows(sales):
    inv.check_baseline_fixed_rows(bl.fit, bl.predict, sales)


def test_k10c_metrics_reproducible(val_pred, sales, tmp_path):
    path = tmp_path / "pred.csv"
    val_pred.to_csv(path, index=False)
    saved = pd.read_csv(path, parse_dates=["Datum"])
    validation = sales.loc[sales["Datum"].between(inv.VAL_FIRST, inv.VAL_LAST)]
    inv.check_metrics_reproducible(bl.metric_table(val_pred), saved, validation)


def test_k12_weekday_order(val_pred):
    inv.check_weekday_order(bl.metric_table(val_pred))


# --- Kaggle submission (K17, K18) --------------------------------------------
# Needs the Kaggle test file in data/kaggle/test.csv (not in the repository).


@pytest.fixture(scope="session")
def kaggle_test() -> pd.DataFrame:
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip(f"Kaggle test file missing: put it at {bl.KAGGLE_TEST_FILE}")
    return bl.load_kaggle_test()


def test_k17_submission_file(sales, kaggle_test, tmp_path):
    path = tmp_path / "submission.csv"
    bl.write_submission(bl.test_predictions(sales, kaggle_test), path)
    inv.check_submission(path, kaggle_test)


def test_k18_test_ids(kaggle_test):
    inv.check_test_id_encoding(kaggle_test)


def test_k18_test_forecast_uses_history_only(sales, kaggle_test):
    inv.check_test_predictions_use_history_only(bl.test_predictions, sales, kaggle_test)
