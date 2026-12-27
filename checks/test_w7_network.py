"""Week 7: verify the transformations against raw dates and sales."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "3_Model/W7-01-team-network"))
import w7_data as data


def test_calendar_and_target_boundary():
    rows = pd.DataFrame({
        "Datum": pd.to_datetime(["2015-06-30", "2015-07-01", "2017-12-24"]),
        "Warengruppe": [1, 2, 5], "Umsatz": [10., 30., 900.],
    }, index=[5, 2, 9])
    dates = pd.Series(pd.to_datetime(["2015-06-30"]))
    a = data.prepare(rows, dates)
    b = data.prepare(rows.assign(Umsatz=[10., 30., -1000.]), dates)
    assert a.mean == b.mean == 20 and a.std == b.std == 10
    np.testing.assert_array_equal(a.y, [-1., 1.])
    np.testing.assert_allclose(a.euros(a.yv), [900.])
    pd.testing.assert_frame_equal(a.x, b.x)
    pd.testing.assert_frame_equal(a.xv, b.xv)
    assert a.x.level_2015.tolist() == [0, 1]
    assert a.x.KielerWoche.tolist() == [1, 0]
    assert a.xv.iloc[0][["group_5", "weekday_6", "month_12", "holiday_christmas_eve"]].sum() == 4
    assert a.x.shape == (2, 32)
    assert a.xv.columns.equals(a.x.columns)
    assert not {"Umsatz", "id", "Datum"} & set(a.x)
    with pytest.raises(ValueError, match="duplicate"):
        data.prepare(pd.concat([rows, rows]), dates)


def test_submission_order_and_finite_values():
    ids = pd.Series([1808012, 1808011], name="id")
    out = data.submission(ids, [12., 10.])
    assert out.to_dict("list") == {"id": ids.tolist(), "umsatz": [12., 10.]}
    with pytest.raises(ValueError):
        data.submission(ids, [1., np.nan])
    with pytest.raises(ValueError):
        data.submission(ids, [1.])
    with pytest.raises(ValueError):
        data.submission(pd.Series([1, 1]), [1., 2.])


@pytest.mark.parametrize("bad", [0., -57.35, -14.67])
def test_k17_rejects_nonpositive_exports(bad):
    with pytest.raises(ValueError):
        data.submission(pd.Series([1808011]), [bad])


def test_approved_fallback_only_changes_the_confirmed_id():
    ids = pd.Series([1812246, 1812245])
    raw = np.array([-18.54, 80.])
    assert data.export_mean(ids, raw).umsatz.tolist() == [72.46455949165052, 80.]
    assert raw[0] == -18.54
    with pytest.raises(ValueError):
        data.export_mean(ids, np.array([3., -1.]))
