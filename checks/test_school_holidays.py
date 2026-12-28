"""Card 5: school holidays Schleswig-Holstein (K21 and model checks).
Run all checks with:  uv run pytest checks

K21a  every school year 2012/13 - 2018/19 has exactly one autumn, Christmas, Easter
      and summer holiday and one bridge day after Ascension; periods do not overlap;
      the dates cover the whole sales period and the Kaggle test year.
K21b  two school years (2017/18 = validation year, 2018/19 = Kaggle year) compared
      with the KMK tables, written out here independently of the CSV; number of
      holiday days counted by hand per year; boundary days on either side.
K21c  the feature depends on the date only (shuffling or removing revenue changes nothing).
K11   the card 5 model has exactly the card 7 inputs plus `school_holiday`.
K9    the model learns from training rows only.
K10d  the validation MAPE equals the value in experiments/LOG.md.
K17/K25  the saved Kaggle file has the Kaggle format and equals the current forecast.
"""

from pathlib import Path

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_linear as lin
import bakery_prep as prep
import bakery_school_holidays as school
import invariants as inv

SETTINGS_07 = dict(trend="step_2015", log_target=True, holidays=True)
SUBMISSION = Path(__file__).resolve().parent.parent / "3_Model" / "output" / "card_05" / "school_holidays_submission.csv"
LOGGED_MAPE = 18.20  # experiments/LOG.md, 2026-12-28 Card 5

SCHOOL_YEARS = ["2012/13", "2013/14", "2014/15", "2015/16", "2016/17", "2017/18", "2018/19"]

# KMK tables FER17_18.pdf and FER18_19.pdf, Schleswig-Holstein row (first and last day).
KMK_2017_18 = {
    "autumn": ("2017-10-16", "2017-10-27"), "christmas": ("2017-12-21", "2018-01-06"),
    "easter": ("2018-03-29", "2018-04-13"), "ascension_bridge": ("2018-05-11", "2018-05-11"),
    "summer": ("2018-07-09", "2018-08-18"),
}
KMK_2018_19 = {
    "autumn": ("2018-10-01", "2018-10-19"), "christmas": ("2018-12-21", "2019-01-04"),
    "easter": ("2019-04-04", "2019-04-18"), "ascension_bridge": ("2019-05-31", "2019-05-31"),
    "summer": ("2019-07-01", "2019-08-10"),
}
# Holiday days counted by hand from the KMK tables:
# validation year 2017-08-01 - 2018-07-31: summer 2017 rest 33 (01.08.-02.09.) + autumn 12
#   + Christmas 17 + Easter 16 + bridge 1 + summer 2018 start 23 (09.07.-31.07.) = 102
# Kaggle year 2018-08-01 - 2019-07-31: summer 2018 rest 18 + autumn 19 + Christmas 15
#   + Easter 15 + bridge 1 + summer 2019 start 31 = 99
DAYS_VALIDATION_YEAR = 102
DAYS_KAGGLE_YEAR = 99


@pytest.fixture(scope="module")
def periods() -> pd.DataFrame:
    return school.load_periods()


def _flag(dates) -> pd.Series:
    return school.school_holiday(pd.Series(pd.to_datetime(dates)))


# --- K21a: complete and consistent ------------------------------------------

def test_k21a_every_school_year_complete(periods):
    assert list(periods.columns) == ["school_year", "type", "first_day", "last_day", "source"]
    assert sorted(periods["school_year"].unique()) == SCHOOL_YEARS
    for year, rows in periods.groupby("school_year"):
        assert sorted(rows["type"]) == sorted(school.TYPES), f"{year}: types {sorted(rows['type'])}"
    assert (periods["first_day"] <= periods["last_day"]).all(), "A period ends before it starts"
    assert periods["source"].str.startswith("https://www.kmk.org/").all(), "Every period needs its KMK source"
    ordered = periods.sort_values("first_day")
    assert (ordered["first_day"].iloc[1:].to_numpy() > ordered["last_day"].iloc[:-1].to_numpy()).all(), (
        "Two holiday periods overlap"
    )
    # Holiday periods before the first sales date and after the end of the Kaggle year.
    assert ordered["first_day"].iloc[0] < inv.FIRST_DATE
    assert ordered["last_day"].iloc[-1] > pd.Timestamp("2019-07-31")


def test_k21a_summer_holidays_move_between_years(periods):
    """The summer holidays start on a different date each year, so the flag is not the same as a month."""
    summer = periods[periods["type"] == "summer"]
    assert summer["first_day"].dt.strftime("%m-%d").nunique() == len(summer)


# --- K21b: compared with the KMK tables ---------------------------------------

@pytest.mark.parametrize("year,expected", [("2017/18", KMK_2017_18), ("2018/19", KMK_2018_19)])
def test_k21b_matches_kmk_table(periods, year, expected):
    rows = periods[periods["school_year"] == year].set_index("type")
    for kind, (first, last) in expected.items():
        assert rows.loc[kind, "first_day"] == pd.Timestamp(first), f"{year} {kind}: first day"
        assert rows.loc[kind, "last_day"] == pd.Timestamp(last), f"{year} {kind}: last day"


@pytest.mark.parametrize("start,end,expected", [
    ("2017-08-01", "2018-07-31", DAYS_VALIDATION_YEAR),
    ("2018-08-01", "2019-07-31", DAYS_KAGGLE_YEAR),
])
def test_k21b_number_of_holiday_days(start, end, expected):
    assert _flag(pd.date_range(start, end)).sum() == expected


def test_k21b_boundary_days():
    holiday = ["2017-10-16", "2017-10-27", "2017-12-21", "2018-01-06", "2018-05-11", "2018-07-09",
               "2018-08-18", "2018-10-01", "2019-01-04", "2019-04-18", "2019-07-01"]
    school_day = ["2017-10-13", "2017-10-30", "2017-12-20", "2018-01-08", "2018-05-10", "2018-07-06",
                  "2018-08-20", "2018-09-28", "2019-01-07", "2019-04-03", "2019-05-30"]
    assert _flag(holiday).tolist() == [1] * len(holiday)
    assert _flag(school_day).tolist() == [0] * len(school_day)


# --- K21c: date only ----------------------------------------------------------

def test_k21c_feature_depends_on_date_only(joined):
    inv.check_holiday_feature_date_only(lambda rows: school.school_holiday(rows["Datum"]), joined)


# --- K11, K9: the card 5 model -----------------------------------------------

def test_card5_adds_only_school_holiday(joined, kiwo):
    dates = kiwo["Datum"]
    reference, reference_pred = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS_07)
    models, pred = lin.validation_run(joined, kiel_week_dates=dates, school_holidays=True, **SETTINGS_07)
    for group, model in reference.items():
        inv.check_model_inputs({group: models[group]}, [*model.feature_names_in_, "school_holiday"])
    keys = ["Datum", "Warengruppe", "Umsatz"]
    pd.testing.assert_frame_equal(pred[keys], reference_pred[keys])
    inv.check_forecast_scale(pred, prep.split(joined)[0])
    inv.check_model_training_only(
        lambda data: lin.validation_run(data, kiel_week_dates=dates, school_holidays=True, **SETTINGS_07),
        joined,
    )


def test_card5_without_switch_unchanged(joined, kiwo):
    """The new switch is off by default: card 7 forecasts stay the same."""
    dates = kiwo["Datum"]
    _, before = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS_07)
    _, off = lin.validation_run(joined, kiel_week_dates=dates, school_holidays=False, **SETTINGS_07)
    pd.testing.assert_frame_equal(before, off)


# --- K10d, K17/K25: logged result and saved Kaggle file -----------------------

def test_k10d_card5_mape_logged(joined, kiwo):
    if LOGGED_MAPE is None:
        pytest.fail("Card 5 has no logged MAPE yet: run the notebook and set LOGGED_MAPE from experiments/LOG.md")
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    _, pred = lin.validation_run(data, kiel_week_dates=kiwo["Datum"], school_holidays=True, **SETTINGS_07)
    assert round(bl.mape(pred["Umsatz"], pred["pred"]), 2) == LOGGED_MAPE


def test_k25_card5_submission(sales, kiwo):
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip("Local Kaggle test file missing")
    test = bl.load_kaggle_test()
    fresh = lin.test_predictions(sales, test, kiel_week_dates=kiwo["Datum"], school_holidays=True, **SETTINGS_07)
    inv.check_saved_submission(SUBMISSION, fresh, test)
