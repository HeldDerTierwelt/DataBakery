"""Red before green: every check must fail on deliberately broken data.

If one of these tests fails, the corresponding check cannot catch the error
it is meant to catch.
"""

import pandas as pd
import pytest

import bakery_holidays as hol
import bakery_prep as prep
import invariants as inv


def test_k1_catches_duplicate_row(sales, raw_sales_data_lines):
    broken = pd.concat([sales, sales.iloc[[0]]], ignore_index=True)
    with pytest.raises(AssertionError):
        inv.check_sales_shape_and_keys(broken, raw_sales_data_lines)


def test_k1_catches_wrong_id(sales, raw_sales_data_lines):
    broken = sales.copy()
    broken.loc[0, "id"] = 1307019  # unique, but says group 9 for a group-1 row
    with pytest.raises(AssertionError):
        inv.check_sales_shape_and_keys(broken, raw_sales_data_lines)


def test_k2_catches_zero_revenue(sales):
    broken = sales.copy()
    broken.loc[0, "Umsatz"] = 0.0
    with pytest.raises(AssertionError):
        inv.check_revenue_positive(broken)


def test_k3_catches_missing_date(sales):
    broken = sales[sales["Datum"] != pd.Timestamp("2016-06-15")]
    with pytest.raises(AssertionError):
        inv.check_calendar(broken)


def test_k3_catches_added_closed_day(sales):
    extra = sales.iloc[[0]].copy()
    extra["Datum"] = pd.Timestamp("2015-12-25")
    with pytest.raises(AssertionError):
        inv.check_calendar(pd.concat([sales, extra], ignore_index=True))


def test_k4_catches_duplicate_weather_date(sales, weather, kiwo):
    weather_dup = pd.concat([weather, weather[weather["Datum"] == pd.Timestamp("2016-06-15")]])
    broken = prep.join(sales, weather_dup, kiwo)
    with pytest.raises(AssertionError):
        inv.check_join(broken, sales, kiwo)


def test_k4_catches_unfilled_kiel_week(joined, sales, kiwo):
    broken = joined.copy()
    broken.loc[broken["KielerWoche"] == 0, "KielerWoche"] = float("nan")
    with pytest.raises(AssertionError):
        inv.check_join(broken, sales, kiwo)


def test_k4_catches_substituted_key(joined, sales, kiwo):
    broken = joined.copy()
    broken.loc[broken.index[0], "Warengruppe"] = 99
    with pytest.raises(AssertionError, match="sales keys"):
        inv.check_join(broken, sales, kiwo)


def test_k4_catches_swapped_event_dates(joined, sales, kiwo):
    event_counts = joined.loc[joined["KielerWoche"].eq(1)].groupby("Datum").size()
    other_counts = joined.loc[joined["KielerWoche"].eq(0)].groupby("Datum").size()
    event_date = event_counts.index[0]
    other_date = other_counts[other_counts.eq(event_counts.iloc[0])].index[0]
    broken = joined.copy()
    broken.loc[broken["Datum"].eq(event_date), "KielerWoche"] = 0
    broken.loc[broken["Datum"].eq(other_date), "KielerWoche"] = 1
    with pytest.raises(AssertionError, match="raw event calendar"):
        inv.check_join(broken, sales, kiwo)


def _filled(joined):
    return prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))


def test_k5_catches_unflagged_gap(joined):
    broken = _filled(joined)
    # pretend one gap day was filled but not flagged
    broken.loc[broken["Datum"] == pd.Timestamp("2017-10-04"), "Wetter_fehlt"] = 0
    with pytest.raises(AssertionError):
        inv.check_weather_fill(broken, joined)


def test_k5_catches_changed_measured_value(joined):
    broken = _filled(joined)
    # pretend the fill overwrote a measured temperature
    broken.loc[broken.index[0], "Temperatur"] += 1.0
    with pytest.raises(AssertionError):
        inv.check_weather_fill(broken, joined)


def test_k5_catches_dropped_rows(joined):
    filled = _filled(joined)
    broken = filled[filled["Wetter_fehlt"] == 0]  # the old behaviour: gap days removed
    with pytest.raises(AssertionError):
        inv.check_weather_fill(broken, joined)


def test_k5_catches_fill_values_from_all_years(joined):
    def leaky_fill_values(data):
        days = data[["Datum", *prep.WEATHER_REQUIRED]].drop_duplicates("Datum")
        return days.groupby(days["Datum"].dt.month)[prep.WEATHER_REQUIRED].mean()
    with pytest.raises(AssertionError):
        inv.check_fill_values_training_only(leaky_fill_values, joined)


def test_k5_catches_wrong_monthly_fill(joined, sales, weather):
    values = prep.weather_fill_values(joined) + 1
    broken = prep.fill_weather_gaps(joined, values)
    with pytest.raises(AssertionError, match="raw training monthly mean"):
        inv.check_weather_fill_means(broken, joined, sales, weather)


def test_k6_catches_validation_day_in_training(joined):
    kept = _filled(joined)
    train, val = prep.split(kept)
    moved = val[val["Datum"] == val["Datum"].min()]
    with pytest.raises(AssertionError):
        inv.check_split(pd.concat([train, moved]), val.drop(moved.index), kept)


def test_k6_catches_test_year_date(joined):
    kept = _filled(joined)
    future = kept.iloc[[0]].copy()
    future["Datum"] = pd.Timestamp("2018-08-01")
    broken = pd.concat([kept, future], ignore_index=True)
    train, val = prep.split(broken)
    with pytest.raises(AssertionError):
        inv.check_split(train, val, broken)


def test_k13_catches_missing_holiday(sales):
    import bakery_holidays as hol
    public_holidays = hol.public_holidays_sh(inv.FIRST_DATE, inv.LAST_DATE)
    # pretend the source forgot Ascension Day 2015
    broken = public_holidays[public_holidays["Datum"] != pd.Timestamp("2015-05-14")]
    with pytest.raises(AssertionError):
        inv.check_public_holidays(broken, sales)


def test_k13_catches_wrong_holiday_date(sales):
    import bakery_holidays as hol
    public_holidays = hol.public_holidays_sh(inv.FIRST_DATE, inv.LAST_DATE)
    # pretend the source puts German Unity Day 2016 one day late (an ordinary open day)
    broken = public_holidays.copy()
    broken.loc[broken["Datum"] == pd.Timestamp("2016-10-03"), "Datum"] = pd.Timestamp("2016-10-04")
    with pytest.raises(AssertionError):
        inv.check_public_holidays(broken, sales)


# --- K14-K16: holiday feature -------------------------------------------------

@pytest.fixture(scope="module")
def prepared(joined):
    filled = _filled(joined)
    train, val = prep.split(filled)
    return pd.concat([train.assign(split="train"), val.assign(split="validation")])


@pytest.fixture(scope="module")
def columns(prepared):
    return hol.interaction_columns(prepared[prepared["split"] == "train"])


def test_k14_catches_feature_from_sales(prepared, columns):
    def leaky(data):
        # "open" read from the sales: a holiday counts only if revenue is high
        out = hol.holiday_features(data, columns)
        out["open_holiday_g1"] = ((out["day_type"] == "open_holiday") & (data["Umsatz"] > 100)).astype(int)
        return out
    with pytest.raises(AssertionError):
        inv.check_holiday_feature_date_only(leaky, prepared)


def test_k15_catches_good_friday_as_open(prepared):
    def with_good_friday(dates):
        types = hol.day_type(dates)
        is_good_friday = pd.Series(pd.to_datetime(dates)).reset_index(drop=True).isin(inv.GOOD_FRIDAYS)
        return types.mask(is_good_friday, "open_holiday")
    with pytest.raises(AssertionError):
        inv.check_holiday_day_types(hol.day_type(prepared["Datum"]), prepared, with_good_friday)


def test_k15_catches_missing_special_day(prepared):
    broken = hol.day_type(prepared["Datum"])
    broken[(prepared["Datum"] == pd.Timestamp("2015-12-31")).to_numpy()] = "normal"
    with pytest.raises(AssertionError):
        inv.check_holiday_day_types(broken, prepared, hol.day_type)


def test_k16_catches_column_in_wrong_group(prepared, columns):
    broken = hol.holiday_features(prepared, columns)
    # pretend the bread column is also set on the rolls rows of the same holidays
    broken.loc[(broken["day_type"] == "open_holiday") & (broken["Warengruppe"] == 2), "open_holiday_g1"] = 1
    with pytest.raises(AssertionError):
        inv.check_holiday_interactions(broken, columns, prepared["split"] == "train")


def test_k16_catches_always_zero_column(prepared, columns):
    extra = [*columns, "open_holiday_g6"]  # seasonal bread never sells on an open holiday
    with pytest.raises(AssertionError):
        inv.check_holiday_interactions(hol.holiday_features(prepared, extra), extra, prepared["split"] == "train")


# --- Card 1: baseline checks ---------------------------------------------------

import bakery_baseline as bl  # noqa: E402


def _split(joined):
    return prep.split(prep.fill_weather_gaps(joined, prep.weather_fill_values(joined)))


def test_k6b_catches_missing_date(joined):
    train, val = _split(joined)
    with pytest.raises(AssertionError):
        inv.check_split_dates(train, val[val["Datum"] != pd.Timestamp("2018-03-01")])


def test_k8_catches_added_zero_row(joined, sales):
    _, val = _split(joined)
    extra = val.iloc[[0]].assign(Datum=pd.Timestamp("2017-12-25"), Umsatz=0.0)
    with pytest.raises(AssertionError):
        inv.check_no_added_rows(pd.concat([val, extra]), sales, validation=True)


def test_k8_catches_missing_first_training_day(joined, sales):
    train, _ = _split(joined)
    with pytest.raises(AssertionError, match="raw rows missing"):
        inv.check_no_added_rows(train[train["Datum"].gt(inv.FIRST_DATE)], sales, validation=False)


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf")])
def test_k10_catches_nonfinite_prediction(joined, bad_value):
    _, val = _split(joined)
    pred = val[["Datum", "Warengruppe", "Umsatz"]].assign(baseline=100.0)
    pred.loc[pred.index[0], "baseline"] = bad_value
    with pytest.raises(AssertionError, match="Missing or infinite"):
        inv.check_baseline_predictions(pred, val)


def test_k10_catches_leaky_baseline(joined):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))

    def leaky(d):  # fitted on all rows, incl. validation
        _, val = prep.split(d)
        return bl.predict(bl.fit(d), val)

    with pytest.raises(AssertionError):
        inv.check_baseline_training_only(leaky, data)


def test_k10_catches_wrong_logged_mape(monkeypatch):
    monkeypatch.setattr(inv, "BASELINE_VAL_MAPE", 12.34)
    with pytest.raises(AssertionError):
        inv.check_baseline_mape_logged(20.0)


def test_k10b_catches_median_instead_of_mean(sales):
    def fit_median(train):
        t = bl.fit(train)
        keys = ["Warengruppe", train["Datum"].dt.weekday.rename("wd"), train["Datum"].dt.month.rename("m")]
        t["group_weekday_month"] = train.groupby(keys)["Umsatz"].median()
        return t

    with pytest.raises(AssertionError):
        inv.check_baseline_fixed_rows(fit_median, bl.predict, sales)


def test_k10c_catches_wrong_metric(joined, sales):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    pred = bl.validation_predictions(data)
    metrics = bl.metric_table(pred)
    metrics.loc[metrics["segment"] == "overall", "MAPE"] += 1
    validation = sales.loc[sales["Datum"].between(inv.VAL_FIRST, inv.VAL_LAST)]
    with pytest.raises(AssertionError, match="recomputed"):
        inv.check_metrics_reproducible(metrics, pred, validation)


def test_k10c_catches_altered_actuals(joined, sales):
    pred = bl.validation_predictions(_filled(joined))
    pred.loc[pred.index[0], "Umsatz"] += 1
    validation = sales.loc[sales["Datum"].between(inv.VAL_FIRST, inv.VAL_LAST)]
    with pytest.raises(AssertionError, match="raw validation revenue"):
        inv.check_metrics_reproducible(bl.metric_table(pred), pred, validation)


def test_k12_catches_alphabetical_weekdays(joined):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    metrics = bl.metric_table(bl.validation_predictions(data))
    wd = metrics[metrics["segment"] == "weekday"].sort_values("value")
    broken = pd.concat([metrics[metrics["segment"] != "weekday"], wd])
    with pytest.raises(AssertionError):
        inv.check_weekday_order(broken)


# --- K17, K18: Kaggle submission (skipped without data/kaggle/test.csv) -------


@pytest.fixture(scope="module")
def kaggle_test():
    if not bl.KAGGLE_TEST_FILE.exists():
        pytest.skip(f"Kaggle test file missing: put it at {bl.KAGGLE_TEST_FILE}")
    return bl.load_kaggle_test()


@pytest.fixture(scope="module")
def good_submission(sales, kaggle_test):
    return pd.DataFrame({"id": kaggle_test["id"], "umsatz": bl.test_predictions(sales, kaggle_test)["baseline"]})


def test_k17_catches_wrong_header(good_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    good_submission.rename(columns={"umsatz": "Umsatz"}).to_csv(path, index=False)
    with pytest.raises(AssertionError):
        inv.check_submission(path, kaggle_test)


def test_k17_catches_missing_id(good_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    good_submission.iloc[1:].to_csv(path, index=False)
    with pytest.raises(AssertionError):
        inv.check_submission(path, kaggle_test)


def test_k17_catches_duplicated_id(good_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    bad = good_submission.copy()
    bad.loc[1, "id"] = bad.loc[0, "id"]
    bad.to_csv(path, index=False)
    with pytest.raises(AssertionError):
        inv.check_submission(path, kaggle_test)


def test_k17_catches_zero_prediction(good_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    bad = good_submission.copy()
    bad.loc[0, "umsatz"] = 0.0
    bad.to_csv(path, index=False)
    with pytest.raises(AssertionError):
        inv.check_submission(path, kaggle_test)


def test_k18_catches_nine_digit_ids(kaggle_test):
    bad = kaggle_test.copy()
    bad["id"] = bad["Datum"].dt.strftime("%Y%m%d") + bad["Warengruppe"].astype(str)
    with pytest.raises(AssertionError):
        inv.check_test_id_encoding(bad)


def test_k18_catches_forecast_using_test_year(sales, kaggle_test):
    def leaky(s, test):
        out = bl.predict(bl.fit(s), test)  # no cut at the last sales date
        out.insert(0, "id", test["id"].to_numpy())
        return out

    with pytest.raises(AssertionError):
        inv.check_test_predictions_use_history_only(leaky, sales, kaggle_test)


# --- Card 2: linear regression checks -------------------------------------------

import bakery_linear as lin  # noqa: E402


def test_k11_catches_id_as_input(joined):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    models, _ = lin.validation_run(data)
    with pytest.raises(AssertionError):
        inv.check_model_inputs(models, inv.LINEAR_FEATURES + ["id"])


def test_k11_catches_missing_feature(joined):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    models, _ = lin.validation_run(data, weekday=False)
    with pytest.raises(AssertionError):
        inv.check_model_inputs(models, inv.LINEAR_FEATURES)


def test_k9_catches_fit_on_all_rows(joined):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))

    def leaky(d):  # fitted on training + validation
        _, val = prep.split(d)
        models = lin.fit(d)
        return models, lin.predict(models, val)

    with pytest.raises(AssertionError):
        inv.check_model_training_only(leaky, data)


def test_k9_allows_validation_weather_to_change_forecasts(joined):
    from sklearn.linear_model import LinearRegression

    def run(data):
        train, validation = prep.split(data)
        columns = ["Temperatur"]
        model = LinearRegression().fit(train[columns], train["Umsatz"])
        return {2: model}, validation.assign(pred=model.predict(validation[columns]))

    data = _filled(joined)
    _, original = run(data)
    changed = data.copy()
    changed.loc[changed["Datum"].ge(inv.VAL_FIRST), "Temperatur"] += 10
    _, warmer = run(changed)
    assert not original["pred"].equals(warmer["pred"])
    inv.check_model_training_only(run, data)


def test_k22_catches_runaway_level(sales):
    last = sales[sales["Datum"] >= inv.VAL_FIRST]
    fake = last[["Warengruppe"]].assign(pred=last["Umsatz"].to_numpy() * 1.5)
    with pytest.raises(AssertionError):
        inv.check_test_level(fake, sales)


# --- Card 2b: level column ------------------------------------------------------


def test_k23_catches_wrong_step_date(joined):
    train, _ = prep.split(joined)

    def one_year_late(rows):
        return pd.DataFrame({"level_2015": (rows["Datum"] >= "2016-07-01").astype(int)}, index=rows.index)

    with pytest.raises(AssertionError):
        inv.check_level_step(one_year_late, train)


def test_k23_catches_level_from_revenue(joined):
    train, _ = prep.split(joined)

    def from_revenue(rows):  # "high level" read off the sales instead of the date
        return pd.DataFrame({"level_2015": (rows["Umsatz"] < rows["Umsatz"].median()).astype(int)}, index=rows.index)

    with pytest.raises(AssertionError):
        inv.check_level_step(from_revenue, train)


# --- Card 3: forecasts on the € scale (K24) ------------------------------------

import numpy as np  # noqa: E402


@pytest.fixture(scope="module")
def scale_case(joined):
    train, val = prep.split(joined)
    pred = val[["Warengruppe"]].assign(pred=val["Umsatz"].to_numpy())  # perfect € forecast
    return train, pred


def test_k24_catches_log_values(scale_case):
    train, pred = scale_case
    with pytest.raises(AssertionError):
        inv.check_forecast_scale(pred.assign(pred=np.log(pred["pred"])), train)


def test_k24_catches_zero_forecast(scale_case):
    train, pred = scale_case
    bad = pred.copy()
    bad.iloc[0, bad.columns.get_loc("pred")] = 0.0
    with pytest.raises(AssertionError):
        inv.check_forecast_scale(bad, train)


def test_k24_catches_infinite_forecast(scale_case):
    train, pred = scale_case
    bad = pred.copy()
    bad.iloc[0, bad.columns.get_loc("pred")] = np.inf
    with pytest.raises(AssertionError):
        inv.check_forecast_scale(bad, train)


def test_k24_passes_on_euro_forecast(scale_case):
    train, pred = scale_case
    inv.check_forecast_scale(pred, train)


# --- K10d, K25: logged model results and saved Kaggle files ---------------------


def test_k10d_catches_changed_result():
    with pytest.raises(AssertionError):
        inv.check_model_mape_logged("card_03", 18.80)


def test_k10d_catches_unlogged_run():
    with pytest.raises(AssertionError):
        inv.check_model_mape_logged("card_99", 18.73)


@pytest.fixture(scope="module")
def fresh_submission(sales, kaggle_test):
    return lin.test_predictions(sales, kaggle_test, trend="step_2015", log_target=True)


def test_k25_catches_stale_file(fresh_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    stale = fresh_submission.assign(pred=fresh_submission["pred"] * 1.01)  # e.g. written by older code
    lin.write_submission(stale, path)
    with pytest.raises(AssertionError):
        inv.check_saved_submission(path, fresh_submission, kaggle_test)


def test_k25_catches_missing_row(fresh_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    lin.write_submission(fresh_submission.iloc[1:], path)
    with pytest.raises(AssertionError):
        inv.check_saved_submission(path, fresh_submission, kaggle_test)


def test_k25_passes_on_current_file(fresh_submission, kaggle_test, tmp_path):
    path = tmp_path / "sub.csv"
    lin.write_submission(fresh_submission, path)
    inv.check_saved_submission(path, fresh_submission, kaggle_test)


# --- Card 4: holiday day types (K26, K11 per group) -----------------------------

import bakery_holidays as hol  # noqa: E402


def test_k26_catches_missed_holiday(kaggle_test):
    def without_ascension(dates):
        out = hol.day_type(dates)
        return out.where(pd.Series(pd.to_datetime(dates)).dt.strftime("%Y-%m-%d").to_numpy() != "2019-05-30", "normal")

    with pytest.raises(AssertionError):
        inv.check_test_year_day_types(without_ascension, kaggle_test)


def test_k26_catches_good_friday_in_file(kaggle_test):
    extra = kaggle_test.iloc[[0]].assign(Datum=inv.GOOD_FRIDAY_TEST_YEAR)
    with pytest.raises(AssertionError):
        inv.check_test_year_day_types(hol.day_type, pd.concat([kaggle_test, extra]))


def test_k11_catches_unused_holiday_column(joined):
    data = prep.fill_weather_gaps(joined, prep.weather_fill_values(joined))
    models, _ = lin.validation_run(data, trend="step_2015", log_target=True, holidays=True)
    base = [f for f in inv.LINEAR_FEATURES if f != "trend"] + ["level_2015"]
    with pytest.raises(AssertionError):  # seasonal bread must not get the open-holiday column
        inv.check_model_inputs({6: models[6]}, base + inv.HOLIDAY_COLUMNS)
