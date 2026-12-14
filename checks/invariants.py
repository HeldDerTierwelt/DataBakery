"""Check functions K1-K6 and K13-K16 (canvas block 8).

Each function compares pipeline output with an independent source of truth
(the raw file, the calendar, a fixed list from the data fact sheet, or the
split dates written out literally) and raises AssertionError with a plain
message when something is off.

The tests in this folder call them on the real data (they must pass) and on
deliberately broken data (they must fail), see test_checks_can_fail.py.
"""

from pathlib import Path

import numpy as np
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

def check_join(joined: pd.DataFrame, sales: pd.DataFrame, kiwo: pd.DataFrame) -> None:
    assert len(joined) == len(sales), (
        f"Join changed the row count: {len(sales)} -> {len(joined)} (duplicate keys on the right side?)"
    )
    assert not joined.duplicated(["Datum", "Warengruppe"]).any(), "Join created duplicate (Datum, Warengruppe)"
    keys = ["Datum", "Warengruppe"]
    assert set(joined[keys].itertuples(index=False, name=None)) == set(
        sales[keys].itertuples(index=False, name=None)
    ), "Joined sales keys differ from the raw sales file"
    values = set(joined["KielerWoche"].unique())
    assert values <= {0, 1}, f"KielerWoche has values other than 0/1: {values}"
    assert joined["KielerWoche"].eq(joined["Datum"].isin(kiwo["Datum"]).astype(int)).all(), (
        "Kiel Week flags differ from the raw event calendar"
    )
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


def check_weather_fill_means(filled, joined, sales, weather) -> None:
    """Compare filled cells with means from the raw weather on training sales dates."""
    training_dates = sales.loc[sales["Datum"].between(FIRST_DATE, LAST_TRAIN_DATE), "Datum"]
    daily = weather.loc[weather["Datum"].isin(training_dates)].set_index("Datum")
    assert daily.index.is_unique, "Reference weather must contain one row per date"
    for column in WEATHER_REQUIRED:
        missing = joined[column].isna()
        months = joined.loc[missing, "Datum"].dt.month
        expected = [daily.loc[daily.index.month == month, column].mean() for month in months.unique()]
        by_month = dict(zip(months.unique(), expected))
        np.testing.assert_allclose(
            filled.loc[missing, column], months.map(by_month),
            err_msg=f"Filled {column} differs from the raw training monthly mean",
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


# --- K6b, K8, K10, K10b, K10c, K12: baseline (card 1, issues/01-baseline.md) ----

# Known after the closed-day list: 1,492 calendar days minus 30 closed days in
# training, 365 minus 8 in validation (canvas block 8, K6b).
TRAIN_DATES = 1462
VAL_DATES = 357

# Validation MAPE (%) of the baseline, as recorded in experiments/LOG.md
# (card 1, first run 2026-12-06).
BASELINE_VAL_MAPE = 22.04


def check_split_dates(train: pd.DataFrame, val: pd.DataFrame) -> None:
    """K6b: number of distinct dates per split."""
    assert train["Datum"].nunique() == TRAIN_DATES, (
        f"{train['Datum'].nunique()} training dates, expected {TRAIN_DATES}"
    )
    assert val["Datum"].nunique() == VAL_DATES, (
        f"{val['Datum'].nunique()} validation dates, expected {VAL_DATES}"
    )


def check_no_added_rows(rows: pd.DataFrame, sales: pd.DataFrame, *, validation: bool) -> None:
    """K8: the evaluated rows are exactly the raw sales rows of their period.

    No closed date, no not-offered date x group and no zero-revenue row is added,
    and no raw row is dropped.
    """
    assert not rows.duplicated(["Datum", "Warengruppe"]).any(), "Duplicated (Datum, Warengruppe)"
    lo, hi = (VAL_FIRST, VAL_LAST) if validation else (FIRST_DATE, LAST_TRAIN_DATE)
    raw = sales[sales["Datum"].between(lo, hi)]
    got = set(zip(rows["Datum"], rows["Warengruppe"]))
    exp = set(zip(raw["Datum"], raw["Warengruppe"]))
    assert got == exp, (
        f"{len(got - exp)} rows not in the raw sales file (added), "
        f"{len(exp - got)} raw rows missing"
    )
    closed = rows["Datum"].isin(CLOSED_DAYS).sum()
    assert closed == 0, f"{closed} rows on known closed days"
    assert (rows["Umsatz"] > 0).all(), "Rows with revenue <= 0 (zero rows added?)"


def check_baseline_predictions(pred: pd.DataFrame, val: pd.DataFrame) -> None:
    """K10, part 1: one finite positive baseline value for every evaluated row."""
    keys = ["Datum", "Warengruppe"]
    assert len(pred) == len(val), f"{len(pred)} predictions for {len(val)} validation rows"
    assert pred[keys].reset_index(drop=True).equals(val[keys].reset_index(drop=True)), (
        "Predictions are not on exactly the validation rows (same order)"
    )
    assert np.isfinite(pred["baseline"]).all(), "Missing or infinite baseline forecasts"
    assert (pred["baseline"] > 0).all(), "Baseline values <= 0"


def check_baseline_training_only(predict_fn, data: pd.DataFrame) -> None:
    """K10, part 2: changing validation revenue does not change the baseline."""
    base = predict_fn(data)["baseline"].to_numpy()
    changed = data.copy()
    after = changed["Datum"] > LAST_TRAIN_DATE
    changed.loc[after, "Umsatz"] = changed.loc[after, "Umsatz"] * 10
    assert (predict_fn(changed)["baseline"].to_numpy() == base).all(), (
        "Baseline changes when validation revenue changes: it uses data after the training period"
    )


def check_baseline_mape_logged(mape: float) -> None:
    """K10, part 3: the baseline MAPE equals the value recorded in experiments/LOG.md."""
    assert BASELINE_VAL_MAPE is not None, (
        f"Baseline MAPE {mape:.2f} % not yet recorded in invariants.BASELINE_VAL_MAPE and the LOG"
    )
    assert round(mape, 2) == BASELINE_VAL_MAPE, (
        f"Baseline MAPE {mape:.2f} % differs from the logged {BASELINE_VAL_MAPE} %"
    )


def check_baseline_fixed_rows(fit_fn, predict_fn, sales: pd.DataFrame) -> None:
    """K10b: fixed rows against an independent calculation on the raw file.

    Group x weekday x month: bread on Tuesday 2017-08-08 = mean of all bread Tuesdays in August of
    the training period. Fallbacks (constructed rows, no such cell in training):
    seasonal bread on Wednesday 2018-01-03 -> mean of seasonal bread in January;
    seasonal bread on 2018-07-03 -> mean of seasonal bread over the training period.
    """
    train = sales[sales["Datum"] <= LAST_TRAIN_DATE]
    d = train["Datum"]
    g = train["Warengruppe"]
    cases = [
        ("2017-08-08", 1, "group_weekday_month",
         train.loc[(g == 1) & (d.dt.month == 8) & (d.dt.day_name() == "Tuesday"), "Umsatz"]),
        ("2018-01-03", 6, "group_month", train.loc[(g == 6) & (d.dt.month == 1), "Umsatz"]),
        ("2018-07-03", 6, "group", train.loc[g == 6, "Umsatz"]),
    ]
    rows = pd.DataFrame({"Datum": pd.to_datetime([c[0] for c in cases]),
                         "Warengruppe": [c[1] for c in cases]})
    pred = predict_fn(fit_fn(train), rows)
    for (date, group, level, values), (_, p) in zip(cases, pred.iterrows()):
        assert len(values) > 0, f"No training values for {date}, group {group}"
        assert p["level"] == level, f"{date}, group {group}: fallback level {p['level']}, expected {level}"
        assert abs(p["baseline"] - values.mean()) < 1e-9, (
            f"{date}, group {group}: baseline {p['baseline']:.4f}, expected {values.mean():.4f}"
        )


def check_metrics_reproducible(metrics: pd.DataFrame, saved: pd.DataFrame, validation: pd.DataFrame) -> None:
    """K10c: overall and per-group MAPE/MAE recomputed from the saved prediction file.

    MAPE = mean over rows of |actual - forecast| / actual, in %, rows weighted
    equally (as on Kaggle). Only positive targets.
    """
    check_baseline_predictions(saved, validation)
    np.testing.assert_allclose(
        saved["Umsatz"], validation["Umsatz"], rtol=0, atol=1e-9,
        err_msg="Saved actual revenue differs from raw validation revenue",
    )
    assert (saved["Umsatz"] > 0).all(), "Non-positive targets in the evaluated rows"
    err = (saved["Umsatz"] - saved["baseline"]).abs()
    ape = err / saved["Umsatz"] * 100
    expected = {("overall", "all"): (ape.mean(), err.mean(), len(saved))}
    for grp, idx in saved.groupby("Warengruppe").groups.items():
        expected[("group", str(grp))] = (ape[idx].mean(), err[idx].mean(), len(idx))
    m = metrics.set_index(["segment", "value"])
    for key, (mape, mae, n) in expected.items():
        assert key in m.index, f"Metric table lacks {key}"
        row = m.loc[key]
        assert abs(row["MAPE"] - mape) < 1e-6, f"{key}: MAPE {row['MAPE']:.4f}, recomputed {mape:.4f}"
        assert abs(row["MAE"] - mae) < 1e-6, f"{key}: MAE {row['MAE']:.4f}, recomputed {mae:.4f}"
        assert row["n"] == n, f"{key}: n {row['n']}, recomputed {n}"


def check_weekday_order(metrics: pd.DataFrame) -> None:
    """K12: weekday rows appear Monday -> Sunday."""
    days = list(metrics.loc[metrics["segment"] == "weekday", "value"])
    assert days == WEEKDAYS, f"Weekday order is {days}, expected Monday -> Sunday"


# --- Kaggle submission (K17, K18) ---------------------------------------------

SUBMISSION_HEADER = "id,umsatz"


def check_submission(path, test: pd.DataFrame) -> None:
    """K17: the submission file has header `id,umsatz`, exactly the ids of the
    Kaggle test file (same count, values and order, no duplicates) and finite
    predictions > 0.

    Source of truth: the Kaggle test file and the raw text of the written file.
    Plausible revenue bounds are not agreed yet (plan K17), so not checked.
    """
    with open(path, encoding="utf-8") as f:
        header = f.readline().strip()
    assert header == SUBMISSION_HEADER, f"Header is {header!r}, expected {SUBMISSION_HEADER!r}"
    sub = pd.read_csv(path)
    assert len(sub) == len(test), f"{len(sub)} submission rows for {len(test)} test ids"
    assert not sub["id"].duplicated().any(), f"{sub['id'].duplicated().sum()} duplicated ids"
    assert (sub["id"].to_numpy() == test["id"].to_numpy()).all(), (
        "Submission ids differ from the Kaggle test file (values or order)"
    )
    values = pd.to_numeric(sub["umsatz"], errors="coerce")
    assert values.notna().all() and (values.abs() != float("inf")).all(), "Missing or infinite predictions"
    assert (values > 0).all(), f"{(values <= 0).sum()} predictions <= 0"


def check_test_id_encoding(test: pd.DataFrame) -> None:
    """K18, part 1: each test id is YYMMDD + product group, matching `Datum` and
    `Warengruppe`, and the test year starts right after the sales file."""
    expected = pd.to_datetime(test["Datum"]).dt.strftime("%y%m%d") + test["Warengruppe"].astype(str)
    bad = (test["id"].astype(str) != expected).sum()
    assert bad == 0, f"{bad} test ids do not match YYMMDD + group"
    assert pd.to_datetime(test["Datum"]).min() == LAST_DATE + pd.Timedelta(days=1), (
        "Test period does not start the day after the last sales date"
    )


def check_test_predictions_use_history_only(predict_fn, sales: pd.DataFrame, test: pd.DataFrame,
                                            forecast: str = "baseline") -> None:
    """K18, part 2: every test row gets a forecast from the fitted rule, and the
    forecast uses only sales up to the last sales date (rows dated later, e.g.
    accidentally appended test-year revenue, change nothing)."""
    base = predict_fn(sales, test)
    assert len(base) == len(test), f"{len(base)} forecasts for {len(test)} test rows"
    assert base[forecast].notna().all(), f"{base[forecast].isna().sum()} test rows without forecast"
    fake = test[["Datum", "Warengruppe"]].copy()
    fake["Datum"] = pd.to_datetime(fake["Datum"])
    fake["Umsatz"] = 1e6
    changed = pd.concat([sales, fake], ignore_index=True)
    assert (predict_fn(changed, test)[forecast].to_numpy() == base[forecast].to_numpy()).all(), (
        "Test forecast changes when revenue after the last sales date is added: it uses test-year data"
    )


# --- K9, K11, K22: linear regression per group (card 2) ------------------------

# Feature list of card 2 (issues/02-linear-regression-core.md), written out:
# weekday one-hot with Monday as reference, month one-hot with January as
# reference, and a linear time trend.
LINEAR_FEATURES = (
    [f"weekday_{d}" for d in WEEKDAYS[1:]]
    + [f"month_{m}" for m in range(2, 13)]
    + ["trend"]
)
FORBIDDEN_INPUTS = {"id", "Umsatz", "Datum", "Warengruppe"}
# K22: predicted mean revenue per group in the test year within +-20 % of the
# actual mean in the last labelled year (2017-08-01 - 2018-07-31).
LEVEL_TOLERANCE = 0.20


def check_model_inputs(models: dict, expected: list[str]) -> None:
    """K11: each group's model uses exactly the agreed features; no id, target or raw key."""
    assert not FORBIDDEN_INPUTS & set(expected), f"Forbidden inputs in the feature list: {FORBIDDEN_INPUTS & set(expected)}"
    for group, model in models.items():
        names = list(model.feature_names_in_)
        assert names == expected, f"Group {group}: features {names}, expected {expected}"


def check_model_training_only(run_fn, data: pd.DataFrame) -> None:
    """K9: validation changes must not alter fitted parameters.

    Only target changes must also leave validation forecasts unchanged.
    `run_fn(data)` must return (models per group, validation forecast table).
    """
    models, pred = run_fn(data)
    after = data["Datum"] > LAST_TRAIN_DATE
    targets_changed = data.copy()
    targets_changed.loc[after, "Umsatz"] *= 10
    inputs_changed = data.copy()
    numeric = inputs_changed.select_dtypes("number").columns.difference(["id", "Warengruppe", "Umsatz"])
    inputs_changed.loc[after, numeric] += 100

    target_models, target_pred = run_fn(targets_changed)
    input_models, _ = run_fn(inputs_changed)
    for changed_models in (target_models, input_models):
        assert changed_models.keys() == models.keys(), "Fitted groups changed with validation data"
        for group, model in models.items():
            changed_model = changed_models[group]
            assert list(model.feature_names_in_) == list(changed_model.feature_names_in_), (
                f"Group {group}: selected features changed with validation data"
            )
            original = getattr(model, "regressor_", model)
            changed = getattr(changed_model, "regressor_", changed_model)
            assert np.array_equal(original.coef_, changed.coef_) and original.intercept_ == changed.intercept_, (
                f"Group {group}: coefficients change when validation data changes"
            )
    assert np.array_equal(pred["pred"], target_pred["pred"]), (
        "Validation forecasts change when validation revenue changes"
    )


def check_test_level(test_pred: pd.DataFrame, sales: pd.DataFrame, forecast: str = "pred") -> None:
    """K22: per group, mean forecast in the test year within +-20 % of the actual
    mean revenue in the last labelled year (catches a trend that runs away)."""
    last_year = sales[(sales["Datum"] >= VAL_FIRST) & (sales["Datum"] <= VAL_LAST)]
    actual = last_year.groupby("Warengruppe")["Umsatz"].mean()
    predicted = test_pred.groupby("Warengruppe")[forecast].mean()
    for group, level in actual.items():
        assert group in predicted.index, f"No test forecast for group {group}"
        ratio = predicted[group] / level
        assert abs(ratio - 1) <= LEVEL_TOLERANCE, (
            f"Group {group}: test-year forecast mean {predicted[group]:.1f} is {ratio:.2f} x "
            f"the last year's mean {level:.1f} (allowed {1 - LEVEL_TOLERANCE:.2f}-{1 + LEVEL_TOLERANCE:.2f})"
        )


# --- K23: level column `level_2015` (card 2b) ----------------------------------

LEVEL_STEP_FIRST = pd.Timestamp("2015-07-01")


def check_level_step(feature_fn, rows: pd.DataFrame) -> None:
    """K23: `level_2015` is 0 before 2015-07-01 and 1 from that date on, and it
    depends on the date only (shuffling `Umsatz` leaves it unchanged).

    `feature_fn(rows)` must return a feature table with a `level_2015` column.
    """
    level = feature_fn(rows)["level_2015"]
    expected = (rows["Datum"] >= LEVEL_STEP_FIRST).astype(int)
    wrong = (level.to_numpy() != expected.to_numpy()).sum()
    assert wrong == 0, f"`level_2015` wrong on {wrong} rows (must be 1 exactly from {LEVEL_STEP_FIRST.date()})"
    assert set(level.unique()) == {0, 1}, "`level_2015` must take both values 0 and 1 in these rows"
    shuffled = rows.copy()
    shuffled["Umsatz"] = shuffled["Umsatz"].sample(frac=1, random_state=0).to_numpy()
    assert (feature_fn(shuffled)["level_2015"].to_numpy() == level.to_numpy()).all(), (
        "`level_2015` changes when revenue is shuffled: it must come from the date only"
    )


# --- K24: forecasts on the € scale (card 3, log target) --------------------------

SCALE_RANGE = (0.5, 2.0)  # mean forecast per group vs. training mean


def check_forecast_scale(pred: pd.DataFrame, train: pd.DataFrame, forecast: str = "pred") -> None:
    """K24: every forecast is finite and > 0, and per group the mean forecast lies
    within 0.5-2 x the training mean revenue (catches log values left in the output)."""
    values = pred[forecast]
    assert np.isfinite(values).all(), f"{(~np.isfinite(values)).sum()} forecasts are not finite"
    assert (values > 0).all(), f"{(values <= 0).sum()} forecasts are <= 0"
    level = train.groupby("Warengruppe")["Umsatz"].mean()
    mean_pred = pred.groupby("Warengruppe")[forecast].mean()
    for group, train_mean in level.items():
        ratio = mean_pred[group] / train_mean
        assert SCALE_RANGE[0] <= ratio <= SCALE_RANGE[1], (
            f"Group {group}: mean forecast {mean_pred[group]:.2f} is {ratio:.2f} x the training mean "
            f"{train_mean:.1f}: not on the euro scale?"
        )


# --- K10d, K25: logged model results and saved Kaggle files ---------------------

# Source of truth: validation MAPE (%) as recorded in experiments/LOG.md, and the
# Kaggle file each card's notebook saved. Change a value only together with a LOG entry.
MODEL_RUNS = {
    "card_02":            {"settings": dict(trend="linear"), "mape": 19.88,
                           "submission": "card_02/linear_submission.csv"},
    "card_02b_with_trend": {"settings": dict(trend="linear"), "mape": 19.88,
                           "submission": "card_02b/trend_with_trend_submission.csv"},
    "card_02b_no_trend":  {"settings": dict(trend="none"), "mape": 22.07,
                           "submission": "card_02b/trend_no_trend_submission.csv"},
    "card_02b_level_2015": {"settings": dict(trend="step_2015"), "mape": 19.67,
                           "submission": "card_02b/trend_level_2015_submission.csv"},
    "card_03":            {"settings": dict(trend="step_2015", log_target=True), "mape": 18.73,
                           "submission": "card_03/log_target_submission.csv"},
    "card_04":            {"settings": dict(trend="step_2015", log_target=True, holidays=True), "mape": 18.26,
                           "submission": "card_04/holidays_submission.csv"},
}


def check_model_mape_logged(name: str, mape: float) -> None:
    """K10d: a model card's validation MAPE equals the value recorded in experiments/LOG.md."""
    assert name in MODEL_RUNS, f"Run {name!r} has no logged MAPE in invariants.MODEL_RUNS (add it with its LOG entry)"
    logged = MODEL_RUNS[name]["mape"]
    assert round(mape, 2) == logged, f"{name}: validation MAPE {mape:.2f} % differs from the logged {logged} %"


def check_saved_submission(path, fresh: pd.DataFrame, test: pd.DataFrame, forecast: str = "pred") -> None:
    """K25: the saved Kaggle file has the Kaggle format (K17) and equals the forecast
    the current code produces for the same test rows (catches a stale file)."""
    assert Path(path).exists(), f"Saved Kaggle file missing: {path} (run the card's notebook)"
    check_submission(path, test)
    saved = pd.read_csv(path).set_index("id")["umsatz"]
    current = fresh.set_index("id")[forecast]
    assert saved.index.sort_values().equals(current.index.sort_values()), f"{path}: ids differ from the current forecast"
    diff = (saved - current.loc[saved.index]).abs() / current.loc[saved.index]
    assert (diff < 1e-9).all(), (
        f"{path}: {(diff >= 1e-9).sum()} values differ from the current code (max {diff.max():.2%}); re-run the notebook"
    )


# --- K26, K11: holiday day types in the model (card 4) --------------------------

HOLIDAY_COLUMNS = ["open_holiday", "easter_whit_sunday", "christmas_eve", "new_years_eve"]

# Source of truth: the calendar of the Kaggle year (dates looked up independently:
# German Unity Day, Easter, Ascension, Whitsun 2019; Christmas Eve, New Year's Eve 2018).
TEST_YEAR_DAY_TYPES = {
    "2018-10-03": "open_holiday", "2018-12-24": "christmas_eve", "2018-12-31": "new_years_eve",
    "2019-04-21": "easter_whit_sunday", "2019-04-22": "open_holiday", "2019-05-30": "open_holiday",
    "2019-06-09": "easter_whit_sunday", "2019-06-10": "open_holiday",
}
GOOD_FRIDAY_TEST_YEAR = pd.Timestamp("2019-04-19")

# Columns per group: a day type is used only if the group sold on it in training.
# Seasonal bread (6) never sold on an open public holiday or on Easter/Whit Sunday.
HOLIDAY_COLUMNS_PER_GROUP = {g: HOLIDAY_COLUMNS for g in (1, 2, 3, 4, 5)} | {6: ["christmas_eve", "new_years_eve"]}


def check_test_year_day_types(day_type_fn, test: pd.DataFrame) -> None:
    """K26: in the Kaggle test file exactly the 8 known dates have a holiday day type,
    each the expected one; Good Friday (closed by law) is not in the file."""
    dates = test["Datum"].drop_duplicates().sort_values().reset_index(drop=True)
    assert GOOD_FRIDAY_TEST_YEAR not in set(dates), "Good Friday 2019-04-19 is in the test file (bakery closed by law)"
    types = pd.Series(day_type_fn(dates).to_numpy(), index=dates)
    found = {d.strftime("%Y-%m-%d"): t for d, t in types.items() if t != "normal"}
    assert found == TEST_YEAR_DAY_TYPES, (
        f"Test-year day types differ.\n  expected: {TEST_YEAR_DAY_TYPES}\n  found:    {found}"
    )
