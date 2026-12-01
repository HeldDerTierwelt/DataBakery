"""Weekend and weekday calendar features for the bakery project."""

import pandas as pd


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def weekend_features(data: pd.DataFrame) -> pd.DataFrame:
    """Return date × product features without using revenue or other targets.

    The weekday is ordered Monday to Sunday for reporting. ``is_weekend`` is 1
    on Saturday and Sunday and 0 on all other days.
    """
    out = data[["Datum", "Warengruppe"]].copy()
    out["weekday"] = pd.Categorical(
        out["Datum"].dt.day_name(), categories=WEEKDAYS, ordered=True
    )
    out["is_weekend"] = (out["Datum"].dt.weekday >= 5).astype(int)
    return out
