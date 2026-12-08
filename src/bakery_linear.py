"""Linear regression per product group for card 2 (issues/02-linear-regression-core.md).

One ordinary least-squares model per product group with
- weekday as yes/no columns (Monday is the reference, so it has no column),
- month as yes/no columns (January is the reference),
- a linear time trend: years since 2013-07-01 (a fixed date, nothing is learned).

All features come from the calendar, so the model also works for the Kaggle
test year. Target: `Umsatz` in € (the log target comes in card 3).
"""

import pandas as pd
from sklearn.linear_model import LinearRegression

import bakery_baseline as bl
import bakery_prep as prep

WEEKDAYS = bl.WEEKDAYS
TREND_ORIGIN = pd.Timestamp("2013-07-01")


def feature_names(weekday: bool = True) -> list[str]:
    names = [f"weekday_{d}" for d in WEEKDAYS[1:]] if weekday else []
    return names + [f"month_{m}" for m in range(2, 13)] + ["trend"]


def make_features(rows: pd.DataFrame, weekday: bool = True) -> pd.DataFrame:
    """Feature table from the date only, same index as `rows`."""
    d = rows["Datum"]
    out = pd.DataFrame(index=rows.index)
    if weekday:
        for day in WEEKDAYS[1:]:
            out[f"weekday_{day}"] = (d.dt.day_name() == day).astype(int)
    for m in range(2, 13):
        out[f"month_{m}"] = (d.dt.month == m).astype(int)
    out["trend"] = (d - TREND_ORIGIN).dt.days / 365.25
    return out[feature_names(weekday)]


def fit(train: pd.DataFrame, weekday: bool = True) -> dict[int, LinearRegression]:
    """One linear regression per product group, fitted on the given rows."""
    models = {}
    for group, rows in train.groupby("Warengruppe"):
        models[group] = LinearRegression().fit(make_features(rows, weekday), rows["Umsatz"])
    return models


def predict(models: dict[int, LinearRegression], rows: pd.DataFrame) -> pd.DataFrame:
    """Forecast `pred` for each row with its group's model. Same order as `rows`."""
    weekday = any(n.startswith("weekday_") for n in next(iter(models.values())).feature_names_in_)
    out = rows[[c for c in ["id", "Datum", "Warengruppe", "Umsatz"] if c in rows]].reset_index(drop=True)
    features = make_features(out, weekday)
    out["pred"] = float("nan")
    for group, idx in out.groupby("Warengruppe").groups.items():
        out.loc[idx, "pred"] = models[group].predict(features.loc[idx])
    return out


def validation_run(data: pd.DataFrame, weekday: bool = True):
    """Fit on the training period; return (models, forecasts for every validation row)."""
    train, val = prep.split(data)
    models = fit(train, weekday)
    return models, predict(models, val)


def test_predictions(sales: pd.DataFrame, test: pd.DataFrame, weekday: bool = True) -> pd.DataFrame:
    """Kaggle test year: same model, fitted on all sales up to the last sales date."""
    history = sales[sales["Datum"] <= bl.LAST_SALES_DATE]
    return predict(fit(history, weekday), test)


def write_submission(pred: pd.DataFrame, path) -> pd.DataFrame:
    """Write the Kaggle submission: header `id,umsatz`, one row per test id."""
    sub = pd.DataFrame({"id": pred["id"], "umsatz": pred["pred"]})
    sub.to_csv(path, index=False)
    return sub
