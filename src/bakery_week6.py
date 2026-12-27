"""Week 6 comparisons: build on 02, judge against the frozen incumbent 07."""
import numpy as np
import pandas as pd

import bakery_baseline as bl
import bakery_holidays as hol
import bakery_linear as lin

KEYS = ["Datum", "Warengruppe", "Umsatz"]


def settings(card, dates):
    changes = {
        "03": dict(log_target=True),
        "04": dict(holidays=True),
        "07": dict(kiel_week_dates=dates),
        "04b": dict(holidays=True, weekday_holidays=True),
    }
    return dict(trend="linear", **changes[card])


def compare(sales, dates, card):
    paired = bl.validation_predictions(sales).rename(columns={"baseline": "01"})
    assert len(paired) == 1841 and not paired.duplicated(KEYS[:2]).any()
    configs = {
        "02": dict(trend="linear"),
        "best07": dict(trend="step_2015", log_target=True, holidays=True,
                       kiel_week_dates=dates),
    }
    if card == "04b":
        configs["holiday_only"] = settings("04", dates)
    configs["candidate"] = settings(card, dates)
    for name, config in configs.items():
        _, pred = lin.validation_run(sales, **config)
        pd.testing.assert_frame_equal(paired[KEYS], pred[KEYS])
        paired[name] = pred["pred"]

    segments = bl.segments(paired)
    segments["holiday"] = np.where(hol.day_type(paired.Datum).to_numpy() == "normal", "no", "yes")
    rows = []
    for segment in segments:
        for value, idx in segments.groupby(segment, observed=True, sort=True).groups.items():
            part = paired.loc[idx]
            row = dict(segment=segment, value=str(value), n=len(part))
            for name in ["01", *configs]:
                row[name] = bl.mape(part.Umsatz, part[name])
                row[name + "_mae"] = bl.mae(part.Umsatz, part[name])
            row["vs_02"] = row["candidate"] - row["02"]
            row["vs_best"] = row["candidate"] - row["best07"]
            rows.append(row)
    scores = pd.DataFrame(rows).set_index(["segment", "value"])
    overall = scores.loc[("overall", "all")]
    np.testing.assert_allclose(overall[["01", "02", "best07"]].to_numpy(dtype=float),
                               [22.04, 19.88, 18.19], atol=0.005)
    return paired, scores


def passes(scores, card):
    delta = scores["vs_best"]
    overall = delta.loc[("overall", "all")]
    if card in {"04", "07"}:
        segment = "holiday" if card == "04" else "kiel_week"
        return overall <= 0.2 and delta.loc[(segment, "yes")] <= -5
    return overall <= -0.5 and delta.loc["group"].loc[["1", "2", "5"]].le(1).all()


def export(sales, dates, card, path):
    test = bl.load_kaggle_test()
    config = settings(card, dates)
    models = lin.fit(sales.loc[sales.Datum <= bl.LAST_SALES_DATE], **config)
    pred = lin.predict(models, test, kiel_week_dates=config.get("kiel_week_dates"))
    assert len(test) == 1830 and test.id.is_unique and pred.id.equals(test.id)
    assert np.isfinite(pred.pred).all()
    return lin.write_submission(pred, path)
