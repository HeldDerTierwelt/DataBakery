"""Card 9: days around holidays (K27 and model checks).
Run all checks with:  uv run pytest checks

K27a  the fixed list of usually closed public holidays matches the training data:
      each listed holiday had no sales in at least 3 of 4 training years, every
      other public holiday in training had sales every year.
K27b  fixed calendar examples are flagged correctly (and their neighbours are not);
      number of flagged validation dates counted by hand.
K27c  the columns depend on the date only (shuffling or removing revenue changes nothing).
K11   the card 9 model has exactly the card 7 inputs plus the card 9 columns that occur
      in the group's training rows.
K9    the model learns from training rows only.
K10d  the validation MAPE equals the value in experiments/LOG.md.
K17/K25  the saved Kaggle file has the Kaggle format and equals the current forecast.
"""

from pathlib import Path

import pandas as pd
import pytest

import bakery_baseline as bl
import bakery_days_around as around
import bakery_holidays as hol
import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

SETTINGS_07 = dict(trend="step_2015", log_target=True, holidays=True)
SUBMISSION = Path(__file__).resolve().parent.parent / "3_Model" / "output" / "card_09" / "days_around_submission.csv"
LOGGED_MAPE = 17.97  # experiments/LOG.md, 2026-12-28 Card 9

# Fixed examples, looked up in the calendar by hand.
EXAMPLES = {
    "before_closed_holiday": {
        "yes": ["2018-03-29", "2018-04-30", "2019-04-18", "2019-04-30"],  # Holy Thursday, 30 April
        "no": ["2017-12-24", "2017-12-31", "2018-05-20", "2018-03-28"],   # own day type; Whit Monday not closed
    },
    "after_closed_holiday": {
        "yes": ["2017-12-27", "2018-01-02", "2018-03-31", "2018-05-02", "2018-12-27", "2019-04-20"],
        "no": ["2017-12-26", "2018-01-03", "2018-04-01", "2018-05-22"],   # closed itself; Easter Sunday has own type
    },
    "bridge_day": {
        "yes": ["2017-10-02", "2017-10-30", "2018-04-30", "2018-05-11", "2019-05-31"],
        "no": ["2018-10-02", "2018-10-04", "2018-05-09", "2019-06-11"],   # next to a Wednesday holiday; before Ascension; after Whit Monday
    },
}
# Validation sales dates per column, counted by hand from the calendar:
# before 29.03., 30.04.2018 | after 27.12.17, 02.01., 31.03., 02.05.18 | bridge 02.10., 30.10.17, 30.04., 11.05.18
VALIDATION_DATES = {"before_closed_holiday": 2, "after_closed_holiday": 4, "bridge_day": 4}


def _features(dates) -> pd.DataFrame:
    return around.features(pd.Series(pd.to_datetime(dates)))


# --- K27a: the closed-holiday list matches the training years -----------------

def test_k27a_closed_list_matches_training(sales):
    train_dates = set(sales.loc[sales["Datum"] <= inv.LAST_TRAIN_DATE, "Datum"])
    calendar = hol.public_holidays_sh(inv.FIRST_DATE, inv.LAST_TRAIN_DATE)
    calendar["open"] = calendar["Datum"].isin(train_dates)
    closed_share = 1 - calendar.groupby("holiday")["open"].mean()
    listed = closed_share[closed_share.index.isin(around.CLOSED_HOLIDAYS)]
    others = closed_share[~closed_share.index.isin(around.CLOSED_HOLIDAYS)]
    assert set(listed.index) == set(around.CLOSED_HOLIDAYS), "A listed holiday does not occur in training"
    assert (listed >= 0.75).all(), f"Listed holidays not closed in 3 of 4 years: {listed[listed < 0.75].to_dict()}"
    assert (others == 0).all(), f"Holidays closed in training but not listed: {others[others > 0].to_dict()}"


# --- K27b: fixed examples and counts ----------------------------------------------

@pytest.mark.parametrize("column", around.COLUMNS)
def test_k27b_examples(column):
    yes, no = EXAMPLES[column]["yes"], EXAMPLES[column]["no"]
    assert _features(yes)[column].tolist() == [1] * len(yes), f"{column}: expected 1 on {yes}"
    assert _features(no)[column].tolist() == [0] * len(no), f"{column}: expected 0 on {no}"


def test_k27b_validation_counts(sales):
    val_dates = sales.loc[sales["Datum"].between(inv.VAL_FIRST, inv.VAL_LAST), "Datum"].drop_duplicates()
    counts = _features(val_dates).sum().to_dict()
    assert counts == VALIDATION_DATES


def test_k27b_typed_days_stay_zero(sales):
    dates = sales["Datum"].drop_duplicates().reset_index(drop=True)
    typed = hol.day_type(dates) != "normal"
    assert _features(dates)[typed.to_numpy()].sum().sum() == 0, "A day with a holiday day type got a card 9 flag"


# --- K27c: date only -------------------------------------------------------------

def test_k27c_date_only(joined):
    inv.check_holiday_feature_date_only(lambda rows: around.features(rows["Datum"]), joined)


# --- K11, K9: the card 9 model ----------------------------------------------------

def test_card9_adds_only_days_around(joined, kiwo):
    dates = kiwo["Datum"]
    reference, reference_pred = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS_07)
    models, pred = lin.validation_run(joined, kiel_week_dates=dates, days_around=True, **SETTINGS_07)
    train = prep.split(joined)[0]
    for group, model in reference.items():
        flags = _features(train.loc[train["Warengruppe"] == group, "Datum"])
        present = [c for c in around.COLUMNS if flags[c].sum() > 0]
        inv.check_model_inputs({group: models[group]}, [*model.feature_names_in_, *present])
    assert list(models[1].feature_names_in_[-3:]) == around.COLUMNS, "Bread should use all three columns"
    keys = ["Datum", "Warengruppe", "Umsatz"]
    pd.testing.assert_frame_equal(pred[keys], reference_pred[keys])
    inv.check_forecast_scale(pred, train)
    inv.check_model_training_only(
        lambda data: lin.validation_run(data, kiel_week_dates=dates, days_around=True, **SETTINGS_07), joined
    )


def test_card9_without_switch_unchanged(joined, kiwo):
    dates = kiwo["Datum"]
    _, before = lin.validation_run(joined, kiel_week_dates=dates, **SETTINGS_07)
    _, off = lin.validation_run(joined, kiel_week_dates=dates, days_around=False, **SETTINGS_07)
    pd.testing.assert_frame_equal(before, off)


# --- K10d, K17/K25 ----------------------------------------------------------------

def test_k10d_card9_mape_logged(joined, kiwo):
    if LOGGED_MAPE is None:
        pytest.fail("Card 9 has no logged MAPE yet: run the notebook and set LOGGED_MAPE from experiments/LOG.md")
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    _, pred = lin.validation_run(data, kiel_week_dates=kiwo["Datum"], days_around=True, **SETTINGS_07)
    assert round(bl.mape(pred["Umsatz"], pred["pred"]), 2) == LOGGED_MAPE


def test_k25_card9_submission(sales, kiwo):
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip("Local Kaggle test file missing")
    test = bl.load_kaggle_test()
    fresh = lin.test_predictions(sales, test, kiel_week_dates=kiwo["Datum"], days_around=True, **SETTINGS_07)
    inv.check_saved_submission(SUBMISSION, fresh, test)


# --- Card 9b: two days before closed holidays and "between the years" ------------

SUBMISSION_9B = SUBMISSION.parent.parent / "card_09b" / "two_days_before_between_years_submission.csv"
LOGGED_MAPE_9B = 17.79  # experiments/LOG.md, 2026-12-28 Card 9b

EXAMPLES_9B = {
    "two_days_before_closed_holiday": {
        "yes": ["2017-12-23", "2017-12-30", "2018-03-28", "2018-04-29", "2019-04-17"],
        "no": ["2017-12-22", "2017-12-24", "2018-03-27", "2018-03-29", "2018-05-19"],  # 3 days before; own type; 1 day before; Whit Monday
    },
    "between_years": {
        "yes": ["2017-12-27", "2017-12-28", "2017-12-29", "2017-12-30"],
        "no": ["2017-12-26", "2017-12-31", "2018-01-02", "2018-11-28"],
    },
}
# Validation sales dates, by hand: two days before 23.12., 30.12.2017, 28.03., 29.04.2018 | between 27.-30.12.2017
VALIDATION_DATES_9B = {"two_days_before_closed_holiday": 4, "between_years": 4}


@pytest.mark.parametrize("column", around.EXTENDED_COLUMNS)
def test_k27b_examples_9b(column):
    yes, no = EXAMPLES_9B[column]["yes"], EXAMPLES_9B[column]["no"]
    flags = lambda dates: around.features(pd.Series(pd.to_datetime(dates)), extended=True)[column].tolist()
    assert flags(yes) == [1] * len(yes), f"{column}: expected 1 on {yes}"
    assert flags(no) == [0] * len(no), f"{column}: expected 0 on {no}"


def test_k27b_validation_counts_9b(sales):
    val_dates = sales.loc[sales["Datum"].between(inv.VAL_FIRST, inv.VAL_LAST), "Datum"].drop_duplicates()
    flags = around.features(val_dates, extended=True)
    assert flags[around.EXTENDED_COLUMNS].sum().to_dict() == VALIDATION_DATES_9B
    assert flags[around.COLUMNS].equals(_features(val_dates)), "Extension changed the card 9 columns"


def test_k27c_date_only_9b(joined):
    inv.check_holiday_feature_date_only(lambda rows: around.features(rows["Datum"], extended=True), joined)


def test_card9b_adds_only_two_columns(joined, kiwo):
    dates = kiwo["Datum"]
    reference, reference_pred = lin.validation_run(joined, kiel_week_dates=dates, days_around=True, **SETTINGS_07)
    models, pred = lin.validation_run(joined, kiel_week_dates=dates, days_around="extended", **SETTINGS_07)
    train = prep.split(joined)[0]
    for group, model in reference.items():
        flags = around.features(train.loc[train["Warengruppe"] == group, "Datum"], extended=True)
        present = [c for c in around.EXTENDED_COLUMNS if flags[c].sum() > 0]
        inv.check_model_inputs({group: models[group]}, [*model.feature_names_in_, *present])
    keys = ["Datum", "Warengruppe", "Umsatz"]
    pd.testing.assert_frame_equal(pred[keys], reference_pred[keys])
    inv.check_forecast_scale(pred, train)
    inv.check_model_training_only(
        lambda data: lin.validation_run(data, kiel_week_dates=dates, days_around="extended", **SETTINGS_07), joined
    )


def test_k10d_card9b_mape_logged(joined, kiwo):
    if LOGGED_MAPE_9B is None:
        pytest.fail("Card 9b has no logged MAPE yet: run the notebook and set LOGGED_MAPE_9B from experiments/LOG.md")
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    _, pred = lin.validation_run(data, kiel_week_dates=kiwo["Datum"], days_around="extended", **SETTINGS_07)
    assert round(bl.mape(pred["Umsatz"], pred["pred"]), 2) == LOGGED_MAPE_9B


def test_k25_card9b_submission(sales, kiwo):
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip("Local Kaggle test file missing")
    test = bl.load_kaggle_test()
    fresh = lin.test_predictions(sales, test, kiel_week_dates=kiwo["Datum"], days_around="extended", **SETTINGS_07)
    inv.check_saved_submission(SUBMISSION_9B, fresh, test)
