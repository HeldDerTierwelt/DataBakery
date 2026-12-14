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
"""

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression

import bakery_baseline as bl
import bakery_holidays as hol
import bakery_prep as prep

WEEKDAYS = bl.WEEKDAYS
TREND_ORIGIN = pd.Timestamp("2013-07-01")
LEVEL_STEP_DATE = pd.Timestamp("2015-07-01")
TREND_COLUMNS = {"linear": ["trend"], "none": [], "step_2015": ["level_2015"]}
HOLIDAY_COLUMNS = hol.DAY_TYPES[1:]  # "normal" is the reference


def feature_names(weekday: bool = True, trend: str = "linear", holidays: bool = False) -> list[str]:
    """All candidate columns; with holidays a group may drop columns it never saw (see `fit`)."""
    names = [f"weekday_{d}" for d in WEEKDAYS[1:]] if weekday else []
    names = names + [f"month_{m}" for m in range(2, 13)] + TREND_COLUMNS[trend]
    return names + (HOLIDAY_COLUMNS if holidays else [])


def make_features(rows: pd.DataFrame, weekday: bool = True, trend: str = "linear",
                  holidays: bool = False, *, kiel_week_dates: pd.Series | None = None) -> pd.DataFrame:
    """Feature table from the date only, same index as `rows`."""
    d = rows["Datum"]
    out = pd.DataFrame(index=rows.index)
    if weekday:
        for day in WEEKDAYS[1:]:
            out[f"weekday_{day}"] = (d.dt.day_name() == day).astype(int)
    for m in range(2, 13):
        out[f"month_{m}"] = (d.dt.month == m).astype(int)
    out["trend"] = (d - TREND_ORIGIN).dt.days / 365.25
    out["level_2015"] = (d >= LEVEL_STEP_DATE).astype(int)
    if holidays:
        types = hol.day_type(d).to_numpy()
        for t in HOLIDAY_COLUMNS:
            out[t] = (types == t).astype(int)
    features = out[feature_names(weekday, trend, holidays)].copy()
    if kiel_week_dates is not None:
        features["KielerWoche"] = d.isin(kiel_week_dates).astype(int)
    return features


def _new_model(log_target: bool):
    if log_target:
        return TransformedTargetRegressor(LinearRegression(), func=np.log, inverse_func=np.exp)
    return LinearRegression()


def fit(train: pd.DataFrame, weekday: bool = True, trend: str = "linear",
        log_target: bool = False, holidays: bool = False, *,
        kiel_week_dates: pd.Series | None = None) -> dict:
    """One linear regression per product group, fitted on the given rows.

    With holidays, a day-type column that is always 0 in a group's training rows
    is left out of that group's model (nothing to learn from it).
    """
    models = {}
    for group, rows in train.groupby("Warengruppe"):
        X = make_features(rows, weekday, trend, holidays, kiel_week_dates=kiel_week_dates)
        unused = [c for c in HOLIDAY_COLUMNS if c in X and X[c].sum() == 0]
        models[group] = _new_model(log_target).fit(X.drop(columns=unused), rows["Umsatz"])
    return models


def _settings(models: dict) -> tuple[bool, str, bool]:
    """Read weekday, trend and holiday setting back from the fitted models' feature names."""
    names = {n for m in models.values() for n in m.feature_names_in_}
    weekday = any(n.startswith("weekday_") for n in names)
    trend = next(t for t, cols in TREND_COLUMNS.items() if set(cols) == names & {"trend", "level_2015"})
    holidays = bool(names & set(HOLIDAY_COLUMNS))
    return weekday, trend, holidays


def predict(models: dict, rows: pd.DataFrame, *, kiel_week_dates: pd.Series | None = None) -> pd.DataFrame:
    """Forecast `pred` for each row with its group's model. Same order as `rows`."""
    weekday, trend, holidays = _settings(models)
    out = rows[[c for c in ["id", "Datum", "Warengruppe", "Umsatz"] if c in rows]].reset_index(drop=True)
    features = make_features(out, weekday, trend, holidays, kiel_week_dates=kiel_week_dates)
    out["pred"] = float("nan")
    for group, idx in out.groupby("Warengruppe").groups.items():
        model = models[group]
        out.loc[idx, "pred"] = model.predict(features.loc[idx, list(model.feature_names_in_)])
    return out


def validation_run(data: pd.DataFrame, weekday: bool = True, trend: str = "linear",
                   log_target: bool = False, holidays: bool = False, *,
                   kiel_week_dates: pd.Series | None = None):
    """Fit on the training period; return (models, forecasts for every validation row)."""
    train, val = prep.split(data)
    models = fit(train, weekday, trend, log_target, holidays, kiel_week_dates=kiel_week_dates)
    return models, predict(models, val, kiel_week_dates=kiel_week_dates)


def test_predictions(sales: pd.DataFrame, test: pd.DataFrame, weekday: bool = True,
                     trend: str = "linear", log_target: bool = False,
                     holidays: bool = False, *, kiel_week_dates: pd.Series | None = None) -> pd.DataFrame:
    """Kaggle test year: same model, fitted on all sales up to the last sales date."""
    history = sales[sales["Datum"] <= bl.LAST_SALES_DATE]
    models = fit(history, weekday, trend, log_target, holidays, kiel_week_dates=kiel_week_dates)
    return predict(models, test, kiel_week_dates=kiel_week_dates)


def write_submission(pred: pd.DataFrame, path) -> pd.DataFrame:
    """Write the Kaggle submission: header `id,umsatz`, one row per test id."""
    sub = pd.DataFrame({"id": pred["id"], "umsatz": pred["pred"]})
    sub.to_csv(path, index=False)
    return sub
