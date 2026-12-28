"""School holidays in Schleswig-Holstein for card 5 (issues/05-school-holidays.md).

Source: the official holiday tables of the Kultusministerkonferenz (KMK), one PDF
per school year, transcribed into data/school_holidays_sh.csv with first and last
holiday day and the PDF link. Types: autumn, christmas, easter, summer and the
single bridge day after Ascension (`ascension_bridge`), which is a fixed holiday
for all schools in Schleswig-Holstein. Movable holiday days (bewegliche
Ferientage) are set by each school, have no published dates and are not included.

The feature `school_holiday` is 1 on every calendar day from the first to the last
holiday day (weekends included), else 0. It depends on the date only, so it is
known for the Kaggle test year in advance.
"""

from pathlib import Path

import pandas as pd

PERIODS_FILE = Path(__file__).resolve().parent.parent / "data" / "school_holidays_sh.csv"
TYPES = ["autumn", "christmas", "easter", "ascension_bridge", "summer"]


def load_periods(path: Path = PERIODS_FILE) -> pd.DataFrame:
    """One row per holiday period: school_year, type, first_day, last_day, source."""
    return pd.read_csv(path, parse_dates=["first_day", "last_day"])


def holiday_dates(periods: pd.DataFrame | None = None) -> pd.DatetimeIndex:
    """Every calendar day that falls in a school holiday period."""
    periods = load_periods() if periods is None else periods
    days = [pd.date_range(row.first_day, row.last_day) for row in periods.itertuples()]
    return pd.DatetimeIndex(sorted(set().union(*days)))


def school_holiday(dates: pd.Series, periods: pd.DataFrame | None = None) -> pd.Series:
    """1 if the date is a school holiday day in Schleswig-Holstein, else 0. Same index as `dates`."""
    return dates.isin(holiday_dates(periods)).astype(int)
