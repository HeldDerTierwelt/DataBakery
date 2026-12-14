"""Card 7: calendar input, training boundary and local submission format."""

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

SETTINGS = dict(trend="step_2015", log_target=True, holidays=True)


@pytest.fixture(scope="module")
def event_calendar() -> pd.DataFrame:
    return prep.load_kiwo()


def test_kiel_week_calendar_on_kaggle_dates(event_calendar):
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip("Local Kaggle test file missing")
    test = bl.load_kaggle_test()
    expected_dates = pd.date_range("2019-06-22", "2019-06-30")
    expected = test["Datum"].isin(expected_dates).astype(int)
    assert set(test.loc[expected.eq(1), "Datum"]) == set(expected_dates)
    features = lin.make_features(test, kiel_week_dates=event_calendar["Datum"])
    pd.testing.assert_series_equal(features["KielerWoche"], expected, check_names=False)


def test_kiel_week_changes_only_one_model_input(joined, event_calendar):
    reference, reference_pred = lin.validation_run(joined, **SETTINGS)
    dates = event_calendar["Datum"]
    models, pred = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS)
    for group, model in reference.items():
        inv.check_model_inputs({group: models[group]}, [*model.feature_names_in_, "KielerWoche"])
    keys = ["Datum", "Warengruppe", "Umsatz"]
    pd.testing.assert_frame_equal(pred[keys], reference_pred[keys])
    inv.check_forecast_scale(pred, prep.split(joined)[0])
    inv.check_model_training_only(
        lambda data: lin.validation_run(data, kiel_week_dates=dates, **SETTINGS), joined
    )


def test_kiel_week_submission(sales, event_calendar, tmp_path):
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip("Local Kaggle test file missing")
    test = bl.load_kaggle_test()
    path = tmp_path / "submission.csv"
    pred = lin.test_predictions(sales, test, kiel_week_dates=event_calendar["Datum"], **SETTINGS)
    lin.write_submission(pred, path)
    inv.check_submission(path, test)
