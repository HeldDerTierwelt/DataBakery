"""Week 6: K11 and paired validation on the original straight trend."""
import numpy as np
import pandas as pd
import pytest

import bakery_linear as lin
import bakery_week6 as week6


@pytest.mark.parametrize("card", ["03", "04", "07", "04b"])
def test_week6_features_and_split(card, sales, kiwo):
    config = week6.settings(card, kiwo["Datum"])
    models, pred = lin.validation_run(sales, **config)
    expected = sales.loc[sales.Datum.between("2017-08-01", "2018-07-31")]
    pd.testing.assert_frame_equal(pred[week6.KEYS], expected[week6.KEYS].reset_index(drop=True))
    assert len(pred) == 1841
    for group, model in models.items():
        names = set(model.feature_names_in_)
        core = set(lin.feature_names(trend="linear"))
        if card == "07":
            core.add("KielerWoche")
        if card in {"04", "04b"}:
            core.update(lin.HOLIDAY_COLUMNS[2:] if group == 6 else lin.HOLIDAY_COLUMNS)
        interactions = {n for n in names if n.startswith("holiday_weekday__")}
        assert names - interactions == core
        assert not interactions or card == "04b"
        assert hasattr(model, "regressor_") == (card == "03")
    if card == "04b":
        assert sum(n.startswith("holiday_weekday__") for m in models.values()
                   for n in m.feature_names_in_) == 48
    changed = sales.copy()
    changed.loc[expected.index, "Umsatz"] *= 2
    _, other = lin.validation_run(changed, **config)
    np.testing.assert_allclose(other.pred, pred.pred)
