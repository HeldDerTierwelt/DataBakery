"""Card 8: smooth season instead of month (K28 and model checks).
Run all checks with:  uv run pytest checks

K28a  the season columns depend on the date only and are identical for the same
      calendar day in different years (29 February = 28 February).
K28b  fixed values worked out by hand: 1 January sin 0 / cos 1; 2 July (day 183 of
      a non-leap year, position 182/365) close to half a year; all values in [-1, 1].
K11   the card 8 model has exactly the card 9b inputs, with the 11 month columns
      replaced by the 6 season columns in the same place.
K9    the model learns from training rows only.
K10d  the validation MAPE equals the value in experiments/LOG.md.
K17/K25  the saved Kaggle file has the Kaggle format and equals the current forecast.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

SETTINGS_9B = dict(trend="step_2015", log_target=True, holidays=True, days_around="extended")
SUBMISSION = Path(__file__).resolve().parent.parent / "3_Model" / "output" / "card_08" / "smooth_season_submission.csv"
LOGGED_MAPE = 17.30  # experiments/LOG.md, 2026-12-28 Card 8
SEASON = lin.SEASON_COLUMNS["fourier3"]
MONTHS = lin.SEASON_COLUMNS["month"]


def _season(dates) -> pd.DataFrame:
    rows = pd.DataFrame({"Datum": pd.to_datetime(dates)})
    return lin.make_features(rows, season="fourier3")[SEASON]


# --- K28a / K28b: the season columns ---------------------------------------------

def test_k28a_same_calendar_day_same_values():
    values = _season(["2014-03-01", "2016-03-01", "2018-03-01", "2019-03-01"])
    assert np.allclose(values.to_numpy(), values.iloc[[0]].to_numpy()), "1 March differs between years"
    leap = _season(["2016-02-28", "2016-02-29"])
    assert np.allclose(leap.iloc[0], leap.iloc[1]), "29 February should equal 28 February"
    dec = _season(["2015-12-31", "2016-12-31"])
    assert np.allclose(dec.iloc[0], dec.iloc[1]), "31 December differs between a normal and a leap year"


def test_k28b_fixed_values():
    jan1 = _season(["2017-01-01"]).iloc[0]
    for k in (1, 2, 3):
        assert jan1[f"season_sin_{k}"] == pytest.approx(0) and jan1[f"season_cos_{k}"] == pytest.approx(1)
    jul2 = _season(["2017-07-02"]).iloc[0]
    angle = 2 * np.pi * 182 / 365
    assert jul2["season_sin_1"] == pytest.approx(np.sin(angle)) and jul2["season_cos_1"] == pytest.approx(np.cos(angle))
    assert jul2["season_cos_1"] < -0.99, "2 July should be about half a year from 1 January"
    year = _season(pd.date_range("2016-01-01", "2016-12-31"))
    assert year.abs().max().max() <= 1


def test_k28a_date_only(joined):
    inv.check_holiday_feature_date_only(lambda rows: _season(rows["Datum"]), joined)


# --- K11, K9: the card 8 model ------------------------------------------------------

def test_card8_replaces_month_only(joined, kiwo):
    dates = kiwo["Datum"]
    reference, reference_pred = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS_9B)
    models, pred = lin.validation_run(joined, kiel_week_dates=dates, season="fourier3", **SETTINGS_9B)
    for group, model in reference.items():
        names = list(model.feature_names_in_)
        first = names.index(MONTHS[0])
        assert names[first:first + len(MONTHS)] == MONTHS
        expected = names[:first] + SEASON + names[first + len(MONTHS):]
        inv.check_model_inputs({group: models[group]}, expected)
    keys = ["Datum", "Warengruppe", "Umsatz"]
    pd.testing.assert_frame_equal(pred[keys], reference_pred[keys])
    inv.check_forecast_scale(pred, prep.split(joined)[0])
    inv.check_model_training_only(
        lambda data: lin.validation_run(data, kiel_week_dates=dates, season="fourier3", **SETTINGS_9B), joined
    )


def test_card8_default_is_month(joined, kiwo):
    dates = kiwo["Datum"]
    _, before = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS_9B)
    _, month = lin.validation_run(joined, kiel_week_dates=dates, season="month", **SETTINGS_9B)
    pd.testing.assert_frame_equal(before, month)


# --- K10d, K17/K25 ----------------------------------------------------------------

def test_k10d_card8_mape_logged(joined, kiwo):
    if LOGGED_MAPE is None:
        pytest.fail("Card 8 has no logged MAPE yet: run the notebook and set LOGGED_MAPE from experiments/LOG.md")
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    _, pred = lin.validation_run(data, kiel_week_dates=kiwo["Datum"], season="fourier3", **SETTINGS_9B)
    assert round(bl.mape(pred["Umsatz"], pred["pred"]), 2) == LOGGED_MAPE


def test_k25_card8_submission(sales, kiwo):
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip("Local Kaggle test file missing")
    test = bl.load_kaggle_test()
    fresh = lin.test_predictions(sales, test, kiel_week_dates=kiwo["Datum"], season="fourier3", **SETTINGS_9B)
    inv.check_saved_submission(SUBMISSION, fresh, test)
