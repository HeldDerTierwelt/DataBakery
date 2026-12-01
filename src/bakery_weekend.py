"""Weekend and weekday calendar features for the bakery project."""

import pandas as pd


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def weekend_features(data: pd.DataFrame) -> pd.DataFrame:
    """Return date × product features without using revenue or other targets.

    ``weekday`` is retained as an ordered label for readable summaries. The
    ``weekday_<day>`` columns are its numeric one-hot representation for
    modeling. The ``is_weekend`` flag is retained as a coarse comparison
    feature: it is 1 on Saturday and Sunday and 0 on all other days.
    """
    out = data[["Datum", "Warengruppe"]].copy()
    out["weekday"] = pd.Categorical(
        out["Datum"].dt.day_name(), categories=WEEKDAYS, ordered=True
    )
    for day in WEEKDAYS:
        out[f"weekday_{day}"] = (out["weekday"] == day).astype(int)
    out["is_weekend"] = (out["Datum"].dt.weekday >= 5).astype(int)
    return out
