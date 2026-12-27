"""Shared calendar inputs; no dependence on other experiment folders."""
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import bakery_prep as prep
import bakery_holidays as holidays

KEY = ["Datum", "Warengruppe"]


MODES = {"reference": (), "temperature": ("Temperatur",),
         "weather": ("Temperatur", "Bewoelkung", "Wetter_fehlt")}


def attach_weather(rows, weather, means=None):
    joined = rows.merge(weather, how="left", on="Datum", validate="many_to_one")
    pd.testing.assert_frame_equal(rows[KEY].reset_index(drop=True), joined[KEY])
    if means is None:
        means = prep.weather_fill_values(joined)
    return prep.fill_weather_gaps(joined, means), means


def features(rows, dates, mode="reference"):
    d = rows.Datum
    categories = {
        "group": (rows.Warengruppe, range(1, 7)),
        "weekday": (d.dt.weekday, range(7)),
        "month": (d.dt.month, range(1, 13)),
        "holiday": (holidays.day_type(d).to_numpy(), holidays.DAY_TYPES),
    }
    out = pd.DataFrame(index=rows.index)
    for name, (values, levels) in categories.items():
        labels = pd.Categorical(values, categories=levels)
        if labels.isna().any():
            raise ValueError(f"Unknown {name}")
        for level in levels:
            out[f"{name}_{level}"] = labels == level
    out["level_2015"] = d >= "2015-07-01"
    out["KielerWoche"] = d.isin(dates)
    for column in MODES[mode]:
        out[column] = rows[column]
    if not np.isfinite(out.to_numpy(dtype=float)).all():
        raise ValueError("Missing or infinite network input")
    return out.astype("float32")


@dataclass
class Dataset:
    train: pd.DataFrame
    val: pd.DataFrame
    x: pd.DataFrame
    xv: pd.DataFrame
    y: np.ndarray
    yv: np.ndarray
    mean: float
    std: float

    def euros(self, z):
        return np.asarray(z, dtype=float).reshape(-1) * self.std + self.mean


def prepare(rows, dates, mode="reference"):
    if rows.duplicated(KEY).any():
        raise ValueError("duplicate date/product")
    train, val = prep.split(rows)
    mean, std = train.Umsatz.mean(), train.Umsatz.std(ddof=0)

    def scale(part):
        return ((part.Umsatz - mean) / std).to_numpy(dtype="float32")

    return Dataset(train, val, features(train, dates, mode), features(val, dates, mode),
                   scale(train), scale(val), mean, std)


def submission(ids, values):
    values = np.asarray(values).reshape(-1)
    if (values <= 0).any():
        raise ValueError("K17 requires positive forecasts; no automatic clipping")
    if ids.hasnans or not ids.is_unique or len(ids) != len(values) or not np.isfinite(values).all():
        raise ValueError("Invalid submission IDs or predictions")
    return pd.DataFrame({"id": ids.to_numpy(), "umsatz": values})


def benchmarks(val):
    frame = val[KEY + ["Umsatz"]].copy()
    for path, col in [
        ("2_BaselineModel/output/baseline_validation_predictions.csv", "baseline"),
        ("3_Model/output/card_07/kiel_week_validation_predictions.csv", "pred"),
    ]:
        ref = pd.read_csv(ROOT / path, parse_dates=["Datum"]).set_index(KEY)
        assert ref.index.is_unique and len(ref) == len(val) == 1841
        ordered = ref.loc[pd.MultiIndex.from_frame(val[KEY])]
        np.testing.assert_allclose(ordered.Umsatz, val.Umsatz)
        frame[col] = ordered[col].to_numpy()
    errors = frame[["baseline", "pred"]].div(frame.Umsatz, axis=0).sub(1).abs().mean()*100
    np.testing.assert_allclose(errors, [22.0422532, 18.1929049])
    return frame.reset_index(drop=True)
