"""Check functions K1-K6 and K13-K16 (canvas block 8).

Each function compares pipeline output with an independent source of truth
(the raw file, the calendar, a fixed list from the data fact sheet, or the
split dates written out literally) and raises AssertionError with a plain
message when something is off.

The tests in this folder call them on the real data (they must pass) and on
deliberately broken data (they must fail), see test_checks_can_fail.py.
"""

import pandas as pd

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# --- Independent sources of truth (from docs/data-fact-sheet.md) -------------

SALES_COLUMNS = ["id", "Datum", "Warengruppe", "Umsatz"]
FIRST_DATE = pd.Timestamp("2013-07-01")
LAST_DATE = pd.Timestamp("2018-07-31")

# The 38 dates without any sales row (branch closed).
CLOSED_DAYS = pd.to_datetime([
    "2013-12-25", "2013-12-26", "2013-12-28", "2014-01-01", "2014-04-18", "2014-05-01",
    "2014-05-03", "2014-05-04", "2014-08-17", "2014-12-25", "2014-12-26", "2015-01-01",
    "2015-04-03", "2015-05-01", "2015-12-25", "2015-12-26", "2016-01-01", "2016-03-24",
    "2016-03-25", "2016-07-07", "2016-07-18", "2016-08-14", "2016-08-15", "2016-12-17",
    "2016-12-25", "2016-12-26", "2017-01-01", "2017-04-14", "2017-05-01", "2017-07-04",
    "2017-10-23", "2017-10-31", "2017-12-25", "2017-12-26", "2018-01-01", "2018-03-30",
    "2018-05-01", "2018-05-21",
])

# Sales dates with missing weather, filled and flagged (DECISIONS.md, "Weather gaps
# filled and flagged"). 2017-10-31 is a closed day, so 12 of the 13 weather-gap
# dates are sales dates.
WEATHER_GAP_DATES = pd.to_datetime([
    "2016-12-11", "2017-10-04", "2017-10-05",
    "2017-10-30", "2017-11-01", "2017-11-02", "2017-11-03", "2017-11-04",
    "2017-11-05", "2017-11-06", "2017-11-07", "2017-11-08",
])
WEATHER_GAP_ROWS = 70
WEATHER_REQUIRED = ["Bewoelkung", "Temperatur", "Windgeschwindigkeit"]

KIWO_ROWS = 223   # sales rows on Kiel Week days
KIWO_DATES = 45   # 5 Kiel Weeks x 9 days, 2014-2018

LAST_TRAIN_DATE = pd.Timestamp("2017-07-31")
VAL_FIRST = pd.Timestamp("2017-08-01")
VAL_LAST = pd.Timestamp("2018-07-31")


# --- K1: raw sales shape and keys -------------------------------------------

def check_sales_shape_and_keys(sales: pd.DataFrame, raw_data_lines: int) -> None:
    assert list(sales.columns) == SALES_COLUMNS, f"Unexpected columns: {list(sales.columns)}"
    assert len(sales) == raw_data_lines, (
        f"Loaded {len(sales)} rows, but the raw file has {raw_data_lines} data lines"
    )
    dup = sales.duplicated(["Datum", "Warengruppe"])
    assert not dup.any(), f"{dup.sum()} duplicated (Datum, Warengruppe) pairs"
    assert sales["id"].is_unique, "id is not unique"
    expected_id = sales["Datum"].dt.strftime("%y%m%d").astype(int) * 10 + sales["Warengruppe"]
    wrong = sales["id"] != expected_id
    assert not wrong.any(), f"{wrong.sum()} ids do not match YYMMDD + product group"


# --- K2: revenue present and positive ----------------------------------------

def check_revenue_positive(sales: pd.DataFrame) -> None:
    missing = sales["Umsatz"].isna().sum()
    assert missing == 0, f"Umsatz missing in {missing} rows"
    nonpos = (sales["Umsatz"] <= 0).sum()
    assert nonpos == 0, f"Umsatz <= 0 in {nonpos} rows (no zero-revenue rows may be added)"


# --- K3: calendar coverage ---------------------------------------------------

def check_calendar(sales: pd.DataFrame) -> None:
    dates = pd.DatetimeIndex(sales["Datum"].unique())
    assert dates.min() == FIRST_DATE, f"First date is {dates.min().date()}, expected {FIRST_DATE.date()}"
    assert dates.max() == LAST_DATE, f"Last date is {dates.max().date()}, expected {LAST_DATE.date()}"
    calendar = pd.date_range(FIRST_DATE, LAST_DATE)
    missing = calendar.difference(dates)
    assert missing.equals(CLOSED_DAYS), (
        f"Missing dates differ from the 38 known closed days. "
        f"Unexpectedly missing: {[d.date() for d in missing.difference(CLOSED_DAYS)]}; "
        f"unexpectedly present: {[d.date() for d in CLOSED_DAYS.difference(missing)]}"
    )
    assert len(dates) == 1819, f"{len(dates)} sales dates, expected 1,819"


# --- K4: joins ---------------------------------------------------------------

def check_join(joined: pd.DataFrame, sales: pd.DataFrame) -> None:
    assert len(joined) == len(sales), (
        f"Join changed the row count: {len(sales)} -> {len(joined)} (duplicate keys on the right side?)"
    )
    assert not joined.duplicated(["Datum", "Warengruppe"]).any(), "Join created duplicate (Datum, Warengruppe)"
    values = set(joined["KielerWoche"].unique())
    assert values <= {0, 1}, f"KielerWoche has values other than 0/1: {values}"
    kw = joined[joined["KielerWoche"] == 1]
    assert len(kw) == KIWO_ROWS, f"{len(kw)} Kiel Week rows, expected {KIWO_ROWS}"
    assert kw["Datum"].nunique() == KIWO_DATES, f"{kw['Datum'].nunique()} Kiel Week dates, expected {KIWO_DATES}"


# --- K5: weather-gap fill ------------------------------------------------------

def check_weather_fill(filled: pd.DataFrame, joined: pd.DataFrame) -> None:
    assert filled.index.equals(joined.index), (
        f"Rows were lost or added while filling weather gaps: {len(joined)} -> {len(filled)}"
    )
    left = filled[WEATHER_REQUIRED].isna().sum()
    assert left.sum() == 0, f"Missing weather left after the fill: {left[left > 0].to_dict()}"

    flagged = filled[filled["Wetter_fehlt"] == 1]
    flagged_dates = pd.DatetimeIndex(sorted(flagged["Datum"].unique()))
    assert flagged_dates.equals(WEATHER_GAP_DATES), (
        f"Flagged dates differ from the 12 known weather-gap dates: {[d.date() for d in flagged_dates]}"
    )
    assert len(flagged) == WEATHER_GAP_ROWS, f"{len(flagged)} rows flagged, expected {WEATHER_GAP_ROWS}"
    assert set(filled["Wetter_fehlt"].unique()) <= {0, 1}, "Wetter_fehlt has values other than 0/1"

    measured = joined[WEATHER_REQUIRED].notna()
    assert filled[WEATHER_REQUIRED].where(measured).equals(joined[WEATHER_REQUIRED]), (
        "A measured weather value was changed by the fill"
    )


def check_fill_values_training_only(fill_values_fn, joined: pd.DataFrame) -> None:
    """Changing the weather after the training period must not change the fill values (no leakage)."""
    base = fill_values_fn(joined)
    assert list(base.index) == list(range(1, 13)), f"Fill values not available for all 12 months: {list(base.index)}"
    assert not base.isna().any().any(), "Fill values contain missing values"
    shifted = joined.copy()
    after_training = shifted["Datum"] > LAST_TRAIN_DATE
    shifted.loc[after_training, WEATHER_REQUIRED] += 100
    assert fill_values_fn(shifted).equals(base), (
        "Fill values change when validation weather changes: they use data after the training period"
    )


# --- K6: time split ----------------------------------------------------------

def check_split(train: pd.DataFrame, val: pd.DataFrame, data: pd.DataFrame) -> None:
    assert len(train) + len(val) == len(data), (
        f"Split lost or duplicated rows: {len(train)} + {len(val)} != {len(data)}"
    )
    assert train["Datum"].max() <= LAST_TRAIN_DATE, (
        f"Training contains {train['Datum'].max().date()}, after {LAST_TRAIN_DATE.date()}"
    )
    assert val["Datum"].min() >= VAL_FIRST and val["Datum"].max() <= VAL_LAST, (
        f"Validation spans {val['Datum'].min().date()} - {val['Datum'].max().date()}, "
        f"expected within {VAL_FIRST.date()} - {VAL_LAST.date()}"
    )
    assert data["Datum"].max() <= VAL_LAST, (
        f"Data contains {data['Datum'].max().date()}, inside the held-back test year"
    )
    overlap = set(train["Datum"]) & set(val["Datum"])
    assert not overlap, f"{len(overlap)} dates are in both training and validation"


# --- K13: public holidays from the `holidays` package --------------------------

# The 20 public holidays with sales (shop open), written out from the check of
# 2026-11-22 (docs/h3-holidays-plan.md). Easter Monday, Ascension Day, Whit Monday,
# German Unity Day, and 1 May 2016.
OPEN_HOLIDAYS = pd.to_datetime([
    "2013-10-03", "2014-04-21", "2014-05-29", "2014-06-09", "2014-10-03",
    "2015-04-06", "2015-05-14", "2015-05-25", "2015-10-03", "2016-03-28",
    "2016-05-01", "2016-05-05", "2016-05-16", "2016-10-03", "2017-04-17",
    "2017-05-25", "2017-06-05", "2017-10-03", "2018-04-02", "2018-05-10",
])
PUBLIC_HOLIDAYS_IN_PERIOD = 46


def check_public_holidays(public_holidays: pd.DataFrame, sales: pd.DataFrame) -> None:
    dates = pd.DatetimeIndex(sorted(public_holidays["Datum"]))
    assert len(dates) == PUBLIC_HOLIDAYS_IN_PERIOD, (
        f"{len(dates)} public holidays in the sales period, expected {PUBLIC_HOLIDAYS_IN_PERIOD}"
    )
    assert dates.min() >= FIRST_DATE and dates.max() <= LAST_DATE, "Public holidays outside the sales period"

    sales_dates = set(sales["Datum"])
    open_dates = pd.DatetimeIndex([d for d in dates if d in sales_dates])
    closed_dates = pd.DatetimeIndex([d for d in dates if d not in sales_dates])
    assert open_dates.equals(OPEN_HOLIDAYS), (
        f"Open public holidays differ from the 20 known ones. "
        f"Unexpected: {[d.date() for d in open_dates.difference(OPEN_HOLIDAYS)]}; "
        f"missing: {[d.date() for d in OPEN_HOLIDAYS.difference(open_dates)]}"
    )
    not_known_closed = closed_dates.difference(CLOSED_DAYS)
    assert len(not_known_closed) == 0, (
        f"Public holidays without sales that are not known closed days: {[d.date() for d in not_known_closed]}"
    )
    assert len(closed_dates) == 26, f"{len(closed_dates)} closed public holidays, expected 26"


# --- K14-K16: holiday feature (DECISIONS.md, 2026-11-26 and 2026-11-27) --------

# Sales dates per holiday day type, written out literally (independent of the
# `holidays` package). Open public holidays: the 20 dates of K13. Special days:
# Easter Sunday and Whit Sunday (Easter + 49 days), 24 and 31 December.
DAY_TYPE_DATES = {
    "open_holiday": OPEN_HOLIDAYS,
    "easter_whit_sunday": pd.to_datetime([
        "2014-04-20", "2014-06-08", "2015-04-05", "2015-05-24", "2016-03-27",
        "2016-05-15", "2017-04-16", "2017-06-04", "2018-04-01", "2018-05-20",
    ]),
    "christmas_eve": pd.to_datetime([
        "2013-12-24", "2014-12-24", "2015-12-24", "2016-12-24", "2017-12-24",
    ]),
    "new_years_eve": pd.to_datetime([
        "2013-12-31", "2014-12-31", "2015-12-31", "2016-12-31", "2017-12-31",
    ]),
}
# Training / validation days per type (DECISIONS.md, "Holiday feature with four day types").
DAY_TYPE_COUNTS = {
    "open_holiday": (17, 3),
    "easter_whit_sunday": (8, 2),
    "christmas_eve": (4, 1),
    "new_years_eve": (4, 1),
}
# Good Friday 2014-2019: closed by law (LÖffZG SH § 4), never an open public holiday.
GOOD_FRIDAYS = pd.to_datetime([
    "2014-04-18", "2015-04-03", "2016-03-25", "2017-04-14", "2018-03-30", "2019-04-19",
])


def check_holiday_feature_date_only(feature_fn, data: pd.DataFrame) -> None:
    """K14: the holiday features depend on the date (and group) only, not on revenue."""
    base = feature_fn(data)
    shuffled = data.copy()
    shuffled["Umsatz"] = shuffled["Umsatz"].sample(frac=1, random_state=0).to_numpy()
    without_revenue = data.drop(columns=["Umsatz"])
    assert feature_fn(shuffled).equals(base), (
        "Holiday features change when revenue is shuffled: they use the target"
    )
    try:
        no_revenue = feature_fn(without_revenue)
    except KeyError as err:
        raise AssertionError(f"Holiday features need the revenue column: {err}") from err
    assert no_revenue.equals(base), "Holiday features differ when revenue is removed"


def check_holiday_day_types(day_types: pd.Series, data: pd.DataFrame, day_type_fn) -> None:
    """K15: day types fall exactly on the known dates, with the decided counts per split."""
    days = data[["Datum", "split"]].assign(day_type=day_types.to_numpy()).drop_duplicates("Datum")
    assert set(days["day_type"]) <= {"normal", *DAY_TYPE_DATES}, (
        f"Unknown day types: {set(days['day_type']) - {'normal', *DAY_TYPE_DATES}}"
    )
    for t, known in DAY_TYPE_DATES.items():
        found = pd.DatetimeIndex(sorted(days.loc[days["day_type"] == t, "Datum"]))
        expected = known[known.isin(days["Datum"])]
        assert found.equals(expected), (
            f"{t}: unexpected {[d.date() for d in found.difference(expected)]}, "
            f"missing {[d.date() for d in expected.difference(found)]}"
        )
        n_train = (days.loc[days["day_type"] == t, "split"] == "train").sum()
        n_val = (days.loc[days["day_type"] == t, "split"] == "validation").sum()
        assert (n_train, n_val) == DAY_TYPE_COUNTS[t], (
            f"{t}: {n_train} training / {n_val} validation days, expected {DAY_TYPE_COUNTS[t]}"
        )
    good_friday = day_type_fn(pd.Series(GOOD_FRIDAYS))
    assert (good_friday != "open_holiday").all(), "Good Friday is labelled an open public holiday"


def check_holiday_interactions(features: pd.DataFrame, columns: list[str], train_mask: pd.Series) -> None:
    """K16: each interaction column is 1 only on its day type and in its own product group."""
    assert columns, "No interaction columns"
    values = features[columns]
    assert set(pd.unique(values.to_numpy().ravel())) <= {0, 1}, "Interaction columns have values other than 0/1"
    assert (values.sum(axis=1) <= 1).all(), "A row has more than one interaction column set to 1"
    for col in columns:
        t, g = col.rsplit("_g", 1)
        expected = (features["day_type"] == t) & (features["Warengruppe"] == int(g))
        assert values[col].astype(bool).equals(expected), f"{col} is 1 on the wrong rows"
        assert values.loc[train_mask, col].sum() > 0, f"{col} is always 0 in training"
    special = features.loc[train_mask, "day_type"] != "normal"
    assert (values.loc[train_mask].sum(axis=1) == special.astype(int)).all(), (
        "A special-day row in training has no interaction column"
    )


# --- Weekend/weekday feature -------------------------------------------------

def check_weekend_feature(features: pd.DataFrame, source: pd.DataFrame) -> None:
    """K20: preserve the source keys and define weekends from the calendar."""
    assert len(features) == len(source), "Weekend feature changed the row count"
    expected_columns = [
        "Datum",
        "Warengruppe",
        "weekday",
        *[f"weekday_{day}" for day in WEEKDAYS],
        "is_weekend",
    ]
    assert list(features.columns) == expected_columns, (
        f"Unexpected weekend feature columns: {list(features.columns)}"
    )
    assert features[["Datum", "Warengruppe"]].reset_index(drop=True).equals(
        source[["Datum", "Warengruppe"]].reset_index(drop=True)
    ), "Weekend feature changed the source key order"
    assert not features.duplicated(["Datum", "Warengruppe"]).any(), (
        "Weekend feature contains duplicate date-product keys"
    )
    assert list(features["weekday"].cat.categories) == [
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    ], "Weekdays are not ordered Monday to Sunday"
    expected_weekday = pd.Categorical(
        source["Datum"].dt.day_name(),
        categories=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        ordered=True,
    )
    assert features["weekday"].equals(pd.Series(expected_weekday, name="weekday")), (
        "Weekday does not match the date"
    )
    for day in WEEKDAYS:
        expected_one_hot = (expected_weekday == day).astype(int)
        assert features[f"weekday_{day}"].reset_index(drop=True).equals(
            pd.Series(expected_one_hot, name=f"weekday_{day}")
        ), f"weekday_{day} does not match the date"
    one_hot = features[[f"weekday_{day}" for day in WEEKDAYS]]
    assert (one_hot.sum(axis=1) == 1).all(), "Each row must have one weekday flag"
    expected_weekend = (source["Datum"].dt.weekday >= 5).astype(int).reset_index(drop=True)
    assert features["is_weekend"].reset_index(drop=True).equals(expected_weekend), (
        "is_weekend is not 1 exactly on Saturday and Sunday"
    )
    assert set(features["is_weekend"].unique()) <= {0, 1}, "is_weekend is not binary"


def check_weekend_feature_date_only(feature_fn, source: pd.DataFrame) -> None:
    """The feature must not change when revenue is shuffled or removed."""
    base = feature_fn(source)
    shuffled = source.copy()
    shuffled["Umsatz"] = shuffled["Umsatz"].sample(frac=1, random_state=0).to_numpy()
    assert feature_fn(shuffled).equals(base), "Weekend feature uses revenue"
    assert feature_fn(source.drop(columns="Umsatz")).equals(base), (
        "Weekend feature requires the target column"
    )
