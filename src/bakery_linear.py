"""Linear regression per product group for card 2 (issues/02-linear-regression-core.md).

One ordinary least-squares model per product group with
- weekday as yes/no columns (Monday is the reference, so it has no column),
- month as yes/no columns (January is the reference),
- a level term, chosen with `trend` (card 2b, issues/02b-trend-variants.md):
  "linear"    years since 2013-07-01 (card 2; a fixed date, nothing is learned),
  "none"      no level term,
  "step_2015" yes/no column `level_2015`, 1 from 2015-07-01 (one-off step down in 2015/16).

All features come from the calendar, so the model also works for the Kaggle
test year. Target: `Umsatz` in €, or with `log_target=True` (card 3,
issues/03-log-target.md) log(`Umsatz`): the model is fitted on the log and the
forecast is turned back into € with exp, so effects act as percentages.

With `holidays=True` (card 4, issues/04-holidays.md) each group's model also
gets the holiday day types from `bakery_holidays.day_type` as yes/no columns
(open_holiday, easter_whit_sunday, christmas_eve, new_years_eve; normal day =
reference). A column is used in a group only if that group sold on such a day
in training (seasonal bread never sold on open holidays or Easter/Whit Sunday).

With `school_holidays=True` (card 5, issues/05-school-holidays.md) each group's
model also gets the yes/no column `school_holiday` from
`bakery_school_holidays.school_holiday` (Schleswig-Holstein, KMK dates).

With `days_around=True` (card 9, issues/09-days-around-holidays.md) each group's
model also gets the yes/no columns from `bakery_days_around.features`
(before_closed_holiday, after_closed_holiday, bridge_day). Like the holiday day
types, a column that is always 0 in a group's training rows is left out.
With `days_around="extended"` (card 9b) the two columns
two_days_before_closed_holiday and between_years are added as well.

With `season="fourier3"` (card 8, issues/08-smooth-season.md) the 11 month
columns are replaced by 6 smooth season columns: sine and cosine of the position
in the year for 3 frequencies (season_sin_1, season_cos_1, ..., season_cos_3).
The position is taken on a fixed non-leap calendar (29 February counts as
28 February), so a calendar day has the same values in every year.
"""

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression

import bakery_baseline as bl
import bakery_days_around as around
import bakery_holidays as hol
import bakery_prep as prep
import bakery_school_holidays as school

WEEKDAYS = bl.WEEKDAYS
TREND_ORIGIN = pd.Timestamp("2013-07-01")
LEVEL_STEP_DATE = pd.Timestamp("2015-07-01")
TREND_COLUMNS = {"linear": ["trend"], "none": [], "step_2015": ["level_2015"]}
HOLIDAY_COLUMNS = hol.DAY_TYPES[1:]  # "normal" is the reference
HOLIDAY_WEEKDAY_PREFIX = "holiday_weekday__"
SEASON_FREQUENCIES = 3
SEASON_COLUMNS = {
    "month": [f"month_{m}" for m in range(2, 13)],  # January is the reference
    "fourier3": [f"season_{f}_{k}" for k in range(1, SEASON_FREQUENCIES + 1) for f in ("sin", "cos")],
}


def year_position(dates: pd.Series) -> pd.Series:
    """Position in the year between 0 and 1 on a fixed non-leap calendar (1 Jan = 0)."""
    day = dates.dt.day.where(~((dates.dt.month == 2) & (dates.dt.day == 29)), 28)
    fixed = pd.to_datetime(pd.DataFrame({"year": 2001, "month": dates.dt.month, "day": day}))
    return pd.Series((fixed.dt.dayofyear.to_numpy() - 1) / 365, index=dates.index)


def _holiday_weekday_columns(dates: pd.Series, features: pd.DataFrame) -> list[str]:
    """Within a group, omit the most common training weekday for each holiday type."""
    weekdays = dates.dt.day_name()
    columns = []
    for holiday in HOLIDAY_COLUMNS:
        counts = weekdays[features[holiday].eq(1)].value_counts().reindex(WEEKDAYS, fill_value=0)
        reference = counts.idxmax()  # Monday-first tie break
        columns.extend(
            f"{HOLIDAY_WEEKDAY_PREFIX}{holiday}__{day}"
            for day in WEEKDAYS if day != reference and counts[day] > 0
        )
    return columns


def _add_holiday_weekdays(features: pd.DataFrame, dates: pd.Series, columns) -> None:
    weekdays = dates.dt.day_name()
    for name in columns:
        holiday, day = name.removeprefix(HOLIDAY_WEEKDAY_PREFIX).split("__")
        features[name] = (features[holiday].eq(1) & weekdays.eq(day)).astype(int)


def feature_names(weekday: bool = True, trend: str = "linear", holidays: bool = False,
                  season: str = "month") -> list[str]:
    """All candidate columns; with holidays a group may drop columns it never saw (see `fit`)."""
    names = [f"weekday_{d}" for d in WEEKDAYS[1:]] if weekday else []
    names = names + SEASON_COLUMNS[season] + TREND_COLUMNS[trend]
    return names + (HOLIDAY_COLUMNS if holidays else [])


def make_features(rows: pd.DataFrame, weekday: bool = True, trend: str = "linear",
                  holidays: bool = False, *, kiel_week_dates: pd.Series | None = None,
                  weekday_holiday_columns: list[str] | None = None,
                  school_holidays: bool = False, days_around: bool | str = False,
                  season: str = "month") -> pd.DataFrame:
    """Feature table from the date only, same index as `rows`."""
    d = rows["Datum"]
    out = pd.DataFrame(index=rows.index)
    if weekday:
        for day in WEEKDAYS[1:]:
            out[f"weekday_{day}"] = (d.dt.day_name() == day).astype(int)
    for m in range(2, 13):
        out[f"month_{m}"] = (d.dt.month == m).astype(int)
    if season == "fourier3":
        angle = 2 * np.pi * year_position(d)
        for k in range(1, SEASON_FREQUENCIES + 1):
            out[f"season_sin_{k}"] = np.sin(k * angle)
            out[f"season_cos_{k}"] = np.cos(k * angle)
    out["trend"] = (d - TREND_ORIGIN).dt.days / 365.25
    out["level_2015"] = (d >= LEVEL_STEP_DATE).astype(int)
    if holidays:
        types = hol.day_type(d).to_numpy()
        for t in HOLIDAY_COLUMNS:
            out[t] = (types == t).astype(int)
    features = out[feature_names(weekday, trend, holidays, season)].copy()
    if kiel_week_dates is not None:
        features["KielerWoche"] = d.isin(kiel_week_dates).astype(int)
    if school_holidays:
        features["school_holiday"] = school.school_holiday(d)
    if days_around:
        extended = days_around == "extended"
        columns = around.COLUMNS + (around.EXTENDED_COLUMNS if extended else [])
        features[columns] = around.features(d, extended=extended).to_numpy()
    if weekday_holiday_columns:
        _add_holiday_weekdays(features, d, weekday_holiday_columns)
    return features


def _new_model(log_target: bool):
    if log_target:
        return TransformedTargetRegressor(LinearRegression(), func=np.log, inverse_func=np.exp)
    return LinearRegression()


def fit(train: pd.DataFrame, weekday: bool = True, trend: str = "linear",
        log_target: bool = False, holidays: bool = False, *,
        kiel_week_dates: pd.Series | None = None, weekday_holidays: bool = False,
        school_holidays: bool = False, days_around: bool | str = False,
        season: str = "month") -> dict:
    """One linear regression per product group, fitted on the given rows.

    With holidays, a day-type column that is always 0 in a group's training rows
    is left out of that group's model (nothing to learn from it).
    """
    if weekday_holidays and not (weekday and holidays):
        raise ValueError("Weekday–holiday interactions require both main effects")
    models = {}
    for group, rows in train.groupby("Warengruppe"):
        X = make_features(rows, weekday, trend, holidays, kiel_week_dates=kiel_week_dates,
                          school_holidays=school_holidays, days_around=days_around, season=season)
        if weekday_holidays:
            columns = _holiday_weekday_columns(rows["Datum"], X)
            _add_holiday_weekdays(X, rows["Datum"], columns)
        unused = [c for c in [*HOLIDAY_COLUMNS, *around.COLUMNS, *around.EXTENDED_COLUMNS]
                  if c in X and X[c].sum() == 0]
        models[group] = _new_model(log_target).fit(X.drop(columns=unused), rows["Umsatz"])
    return models


def _settings(models: dict) -> tuple[bool, str, bool, str]:
    """Read weekday, trend, holiday and season setting back from the fitted models' feature names."""
    names = {n for m in models.values() for n in m.feature_names_in_}
    weekday = any(n.startswith("weekday_") for n in names)
    trend = next(t for t, cols in TREND_COLUMNS.items() if set(cols) == names & {"trend", "level_2015"})
    holidays = bool(names & set(HOLIDAY_COLUMNS))
    season = next(s for s, cols in SEASON_COLUMNS.items() if set(cols) <= names)
    return weekday, trend, holidays, season


def predict(models: dict, rows: pd.DataFrame, *, kiel_week_dates: pd.Series | None = None) -> pd.DataFrame:
    """Forecast `pred` for each row with its group's model. Same order as `rows`."""
    weekday, trend, holidays, season = _settings(models)
    out = rows[[c for c in ["id", "Datum", "Warengruppe", "Umsatz"] if c in rows]].reset_index(drop=True)
    columns = sorted({name for model in models.values() for name in model.feature_names_in_
                      if name.startswith(HOLIDAY_WEEKDAY_PREFIX)})
    names = {name for model in models.values() for name in model.feature_names_in_}
    features = make_features(out, weekday, trend, holidays, kiel_week_dates=kiel_week_dates,
                             weekday_holiday_columns=columns, school_holidays="school_holiday" in names,
                             days_around="extended" if names & set(around.EXTENDED_COLUMNS)
                             else bool(names & set(around.COLUMNS)), season=season)
    out["pred"] = float("nan")
    for group, idx in out.groupby("Warengruppe").groups.items():
        model = models[group]
        out.loc[idx, "pred"] = model.predict(features.loc[idx, list(model.feature_names_in_)])
    return out


def validation_run(data: pd.DataFrame, weekday: bool = True, trend: str = "linear",
                   log_target: bool = False, holidays: bool = False, *,
                   kiel_week_dates: pd.Series | None = None, weekday_holidays: bool = False,
                   school_holidays: bool = False, days_around: bool | str = False,
                   season: str = "month"):
    """Fit on the training period; return (models, forecasts for every validation row)."""
    train, val = prep.split(data)
    models = fit(train, weekday, trend, log_target, holidays, kiel_week_dates=kiel_week_dates,
                 weekday_holidays=weekday_holidays, school_holidays=school_holidays,
                 days_around=days_around, season=season)
    return models, predict(models, val, kiel_week_dates=kiel_week_dates)


def test_predictions(sales: pd.DataFrame, test: pd.DataFrame, weekday: bool = True,
                     trend: str = "linear", log_target: bool = False,
                     holidays: bool = False, *, kiel_week_dates: pd.Series | None = None,
                     school_holidays: bool = False, days_around: bool | str = False,
                     season: str = "month") -> pd.DataFrame:
    """Kaggle test year: same model, fitted on all sales up to the last sales date."""
    history = sales[sales["Datum"] <= bl.LAST_SALES_DATE]
    models = fit(history, weekday, trend, log_target, holidays, kiel_week_dates=kiel_week_dates,
                 school_holidays=school_holidays, days_around=days_around, season=season)
    return predict(models, test, kiel_week_dates=kiel_week_dates)


def write_submission(pred: pd.DataFrame, path) -> pd.DataFrame:
    """Write the Kaggle submission: header `id,umsatz`, one row per test id."""
    sub = pd.DataFrame({"id": pred["id"], "umsatz": pred["pred"]})
    sub.to_csv(path, index=False)
    return sub
