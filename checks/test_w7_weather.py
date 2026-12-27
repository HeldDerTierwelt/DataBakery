"""Input comparison: hold dates, labels and all calendar inputs fixed."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "3_Model/W7-02-Zhouling-weather"))
import weather_data as wd


def test_weather_training_only_and_no_row_loss():
    assert wd.MODES["weather"] == ("Temperatur", "Bewoelkung", "Wetter_fehlt")
    dates = pd.to_datetime(["2015-08-01", "2016-08-01", "2017-08-01", "2017-08-02"])
    sales = pd.DataFrame({"Datum": dates[[0,0,1,2,3]], "Warengruppe": [1,2,1,2,3],
                          "Umsatz": [10.,20.,30.,40.,50.]})
    weather = pd.DataFrame({"Datum": dates[:3], "Temperatur": [10.,20.,90.],
                            "Bewoelkung": [2.,6.,8.], "Windgeschwindigkeit": [4.,6.,8.]})
    days = pd.Series(dates[:1])
    raw = wd.prepare(sales, days)
    joined, means = wd.attach_weather(sales, weather)
    assert means.loc[8, "Temperatur"] == 15
    assert joined.Temperatur.tolist() == [10,10,20,90,15]
    assert joined.Wetter_fehlt.tolist() == [0,0,0,0,1]
    assert joined.Bewoelkung.iloc[-1] == 4
    changed = weather.copy()
    changed.loc[2, "Temperatur"] = -50
    _, other = wd.attach_weather(sales, changed)
    pd.testing.assert_frame_equal(means, other)
    for mode in wd.MODES:
        d = wd.prepare(joined, days, mode)
        pd.testing.assert_frame_equal(d.x[raw.x.columns], raw.x)
        pd.testing.assert_frame_equal(d.xv[raw.xv.columns], raw.xv)
        np.testing.assert_array_equal(d.yv, raw.yv)
        assert np.isfinite(d.xv).all().all()
        if mode != "reference":
            assert "Temperatur" in d.x
    with pytest.raises(pd.errors.MergeError):
        wd.attach_weather(sales, pd.concat([weather, weather]))
