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
"""

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression

import bakery_baseline as bl
import bakery_prep as prep

WEEKDAYS = bl.WEEKDAYS
TREND_ORIGIN = pd.Timestamp("2013-07-01")
LEVEL_STEP_DATE = pd.Timestamp("2015-07-01")
TREND_COLUMNS = {"linear": ["trend"], "none": [], "step_2015": ["level_2015"]}


def feature_names(weekday: bool = True, trend: str = "linear") -> list[str]:
    names = [f"weekday_{d}" for d in WEEKDAYS[1:]] if weekday else []
    return names + [f"month_{m}" for m in range(2, 13)] + TREND_COLUMNS[trend]


def make_features(rows: pd.DataFrame, weekday: bool = True, trend: str = "linear") -> pd.DataFrame:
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
    return out[feature_names(weekday, trend)]


def _new_model(log_target: bool):
    if log_target:
        return TransformedTargetRegressor(LinearRegression(), func=np.log, inverse_func=np.exp)
    return LinearRegression()


def fit(train: pd.DataFrame, weekday: bool = True, trend: str = "linear",
        log_target: bool = False) -> dict:
    """One linear regression per product group, fitted on the given rows."""
    models = {}
    for group, rows in train.groupby("Warengruppe"):
        models[group] = _new_model(log_target).fit(make_features(rows, weekday, trend), rows["Umsatz"])
    return models


def _settings(models: dict[int, LinearRegression]) -> tuple[bool, str]:
    """Read weekday and trend setting back from a fitted model's feature names."""
    names = list(next(iter(models.values())).feature_names_in_)
    weekday = any(n.startswith("weekday_") for n in names)
    trend = next(t for t, cols in TREND_COLUMNS.items() if names == feature_names(weekday, t))
    return weekday, trend


def predict(models: dict[int, LinearRegression], rows: pd.DataFrame) -> pd.DataFrame:
    """Forecast `pred` for each row with its group's model. Same order as `rows`."""
    weekday, trend = _settings(models)
    out = rows[[c for c in ["id", "Datum", "Warengruppe", "Umsatz"] if c in rows]].reset_index(drop=True)
    features = make_features(out, weekday, trend)
    out["pred"] = float("nan")
    for group, idx in out.groupby("Warengruppe").groups.items():
        out.loc[idx, "pred"] = models[group].predict(features.loc[idx])
    return out


def validation_run(data: pd.DataFrame, weekday: bool = True, trend: str = "linear",
                   log_target: bool = False):
    """Fit on the training period; return (models, forecasts for every validation row)."""
    train, val = prep.split(data)
    models = fit(train, weekday, trend, log_target)
    return models, predict(models, val)


def test_predictions(sales: pd.DataFrame, test: pd.DataFrame, weekday: bool = True,
                     trend: str = "linear", log_target: bool = False) -> pd.DataFrame:
    """Kaggle test year: same model, fitted on all sales up to the last sales date."""
    history = sales[sales["Datum"] <= bl.LAST_SALES_DATE]
    return predict(fit(history, weekday, trend, log_target), test)


def write_submission(pred: pd.DataFrame, path) -> pd.DataFrame:
    """Write the Kaggle submission: header `id,umsatz`, one row per test id."""
    sub = pd.DataFrame({"id": pred["id"], "umsatz": pred["pred"]})
    sub.to_csv(path, index=False)
    return sub
