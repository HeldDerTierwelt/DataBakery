"""Baseline for card 1 (issues/01-baseline.md, DECISIONS 2026-12-06).

The baseline forecast for a row (date, product group) is the mean revenue of
that product group on the same weekday in the same month, over the training
period. It uses no recent sales, so it also works for the Kaggle test year.

If a group x weekday x month combination has no training rows, the forecast
falls back to the group x month mean, then to the group mean.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import bakery_holidays as hol
import bakery_prep as prep

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
GROUP_NAMES = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}
# Summer = April-September, winter = October-March (segment "season", canvas block 4).
SUMMER_MONTHS = range(4, 10)

# Kaggle test file: download from the competition's Data tab and put it here.
# It is not in the repository (data/kaggle/ is in .gitignore).
KAGGLE_TEST_FILE = Path(__file__).resolve().parent.parent / "data" / "kaggle" / "test.csv"
# Last date of the sales file; the Kaggle test year starts the day after.
LAST_SALES_DATE = pd.Timestamp("2018-07-31")


def _keys(rows: pd.DataFrame) -> list[pd.Series]:
    return [rows["Warengruppe"], rows["Datum"].dt.weekday.rename("wd"), rows["Datum"].dt.month.rename("m")]


def fit(train: pd.DataFrame) -> dict[str, pd.Series]:
    """Learn the three tables of means from the training rows only."""
    g, wd, m = _keys(train)
    return {
        "group_weekday_month": train.groupby([g, wd, m])["Umsatz"].mean(),
        "group_month": train.groupby([g, m])["Umsatz"].mean(),
        "group": train.groupby(g)["Umsatz"].mean(),
    }


def predict(tables: dict[str, pd.Series], rows: pd.DataFrame) -> pd.DataFrame:
    """Baseline value for each row, plus the level that supplied it.

    Returns `Datum`, `Warengruppe`, `baseline`, `level` (group_weekday_month / group_month /
    group) and, if present in `rows`, `Umsatz`. Same order as `rows`.
    """
    g, wd, m = _keys(rows)
    out = rows[[c for c in ["Datum", "Warengruppe", "Umsatz"] if c in rows]].reset_index(drop=True)
    lookups = [
        ("group_weekday_month", pd.MultiIndex.from_arrays([g, wd, m])),
        ("group_month", pd.MultiIndex.from_arrays([g, m])),
        ("group", pd.Index(g)),
    ]
    out["baseline"] = np.nan
    out["level"] = None
    for level, index in lookups:
        values = tables[level].reindex(index).to_numpy()
        fill = out["baseline"].isna().to_numpy() & ~np.isnan(values)
        out.loc[fill, "baseline"] = values[fill]
        out.loc[fill, "level"] = level
    return out


def validation_predictions(data: pd.DataFrame) -> pd.DataFrame:
    """Fit on the training period and predict every validation row."""
    train, val = prep.split(data)
    return predict(fit(train), val)


def load_kaggle_test(path: Path = KAGGLE_TEST_FILE) -> pd.DataFrame:
    """The Kaggle test file: `id`, `Datum`, `Warengruppe` (no revenue)."""
    return pd.read_csv(path, parse_dates=["Datum"])


def test_predictions(sales: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    """Forecast for the Kaggle test year: the same rule, fitted on all sales up to
    LAST_SALES_DATE (training + validation year). Same order as `test`, with `id`."""
    history = sales[sales["Datum"] <= LAST_SALES_DATE]
    out = predict(fit(history), test)
    out.insert(0, "id", test["id"].to_numpy())
    return out


def write_submission(pred: pd.DataFrame, path) -> pd.DataFrame:
    """Write the Kaggle submission: header `id,umsatz`, one row per test id."""
    sub = pd.DataFrame({"id": pred["id"], "umsatz": pred["baseline"]})
    sub.to_csv(path, index=False)
    return sub


def mape(actual: pd.Series, forecast: pd.Series) -> float:
    """Mean absolute percentage error in %, every row weighted equally (as on Kaggle)."""
    return float(((actual - forecast).abs() / actual).mean() * 100)


def mae(actual: pd.Series, forecast: pd.Series) -> float:
    """Mean absolute error in €."""
    return float((actual - forecast).abs().mean())


def segments(pred: pd.DataFrame) -> pd.DataFrame:
    """Segment labels per row (canvas block 4), from the calendar only."""
    d = pred["Datum"]
    kiwo = prep.load_kiwo()["Datum"]
    day_type = hol.day_type(d).to_numpy()
    return pd.DataFrame({
        "overall": "all",
        "group": pred["Warengruppe"].astype(str),
        "weekday": pd.Categorical(d.dt.day_name(), categories=WEEKDAYS, ordered=True),
        "december_or_holiday": np.where((d.dt.month == 12) | (day_type != "normal"), "yes", "no"),
        "kiel_week": np.where(d.isin(kiwo), "yes", "no"),
        "season": np.where(d.dt.month.isin(SUMMER_MONTHS), "summer", "winter"),
    }, index=pred.index)


def metric_table(pred: pd.DataFrame, forecast: str = "baseline") -> pd.DataFrame:
    """MAPE (%), MAE (€) and row count per segment value. Weekdays Monday -> Sunday."""
    seg = segments(pred)
    rows = []
    for name in seg.columns:
        for value, idx in seg.groupby(name, observed=True, sort=True).groups.items():
            part = pred.loc[idx]
            rows.append({
                "segment": name, "value": str(value), "n": len(part),
                "MAPE": mape(part["Umsatz"], part[forecast]),
                "MAE": mae(part["Umsatz"], part[forecast]),
            })
    return pd.DataFrame(rows)
