"""Days around holidays for card 9 (issues/09-days-around-holidays.md).

Three yes/no columns, built from the calendar only (DECISIONS 2026-12-28, card 9):

- `before_closed_holiday`: the day before a usually closed public holiday
  (Holy Thursday, 30 April; also 24 and 31 December, which already have their own
  day type and are therefore left at 0 here).
- `after_closed_holiday`: the first day after a usually closed public holiday
  (27 December, 2 January, Holy Saturday, 2 May).
- `bridge_day`: a Monday before a Tuesday public holiday or a Friday after a
  Thursday public holiday (any public holiday in Schleswig-Holstein, open or closed).

"Usually closed" is a fixed list, taken from the training years 2013-07 – 2017-07:
the branch had no sales on these holidays in at least 3 of 4 years. Unplanned
closures (e.g. 2016-07-07) are not used: they are not known in advance.
Days that already have a holiday day type (card 4) get 0 in all three columns.
"""

import pandas as pd

import bakery_holidays as hol

COLUMNS = ["before_closed_holiday", "after_closed_holiday", "bridge_day"]

# Closed in at least 3 of the 4 training years (Labor Day: open only in 2016, a Sunday).
CLOSED_HOLIDAYS = ["Christmas Day", "Second Day of Christmas", "New Year's Day", "Good Friday", "Labor Day"]


def _calendar(dates: pd.Series) -> pd.DataFrame:
    start = dates.min() - pd.Timedelta(days=7)
    end = dates.max() + pd.Timedelta(days=7)
    return hol.public_holidays_sh(start, end)


def closed_holiday_dates(dates: pd.Series) -> pd.DatetimeIndex:
    """Dates of the usually closed public holidays around the given dates."""
    calendar = _calendar(dates)
    return pd.DatetimeIndex(calendar.loc[calendar["holiday"].isin(CLOSED_HOLIDAYS), "Datum"])


def features(dates: pd.Series) -> pd.DataFrame:
    """The three yes/no columns for each date (same index as `dates`)."""
    dates = pd.Series(pd.to_datetime(dates))
    public = pd.DatetimeIndex(_calendar(dates)["Datum"])
    closed = closed_holiday_dates(dates)
    one_day = pd.Timedelta(days=1)

    before = (dates + one_day).isin(closed) & ~dates.isin(closed)
    after = (dates - one_day).isin(closed) & ~dates.isin(closed)
    weekday = dates.dt.dayofweek  # Monday = 0
    bridge = (((weekday == 0) & (dates + one_day).isin(public))
              | ((weekday == 4) & (dates - one_day).isin(public))) & ~dates.isin(public)

    already_typed = (hol.day_type(dates).to_numpy() != "normal")
    out = pd.DataFrame({"before_closed_holiday": before, "after_closed_holiday": after,
                        "bridge_day": bridge}, index=dates.index)
    out.loc[already_typed] = False
    return out.astype(int)
