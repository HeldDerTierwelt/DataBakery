"""Card 4b: known calendar examples and a paired, training-only comparison."""

import pandas as pd

import bakery_linear as lin
import bakery_prep as prep
import invariants as inv

SETTINGS = dict(trend="step_2015", log_target=True, holidays=True)


def test_reference_and_unseen_weekdays():
    rows = pd.DataFrame({
        "Datum": pd.to_datetime(["2017-04-17", "2017-06-05", "2017-05-25",
                                 "2017-05-18", "2017-10-03"]),
        "Warengruppe": [2, 2, 2, 2, 2],
        "Umsatz": [10, 11, 20, 12, 14],
    })
    train = rows.iloc[:4]
    models = lin.fit(train, holidays=True, weekday_holidays=True)
    column = "holiday_weekday__open_holiday__Thursday"
    assert [name for name in models[2].feature_names_in_
            if name.startswith("holiday_weekday__")] == [column]
    features = lin.make_features(rows, holidays=True, weekday_holiday_columns=[column])
    assert features[column].tolist() == [0, 0, 1, 0, 0]


def test_paired_validation(joined, kiwo):
    settings = dict(**SETTINGS, kiel_week_dates=kiwo["Datum"])
    reference, reference_pred = lin.validation_run(joined, **settings)
    models, pred = lin.validation_run(joined, weekday_holidays=True, **settings)
    keys = ["Datum", "Warengruppe", "Umsatz"]
    pd.testing.assert_frame_equal(pred[keys], reference_pred[keys])
    assert not pred.duplicated(keys[:2]).any()
    extra_counts = []
    for group, model in models.items():
        base = list(reference[group].feature_names_in_)
        columns = list(model.feature_names_in_)
        assert columns[:len(base)] == base
        assert all(name.startswith("holiday_weekday__") for name in columns[len(base):])
        extra_counts.append(len(columns) - len(base))
    assert sum(extra_counts) == 48
    inv.check_forecast_scale(pred, prep.split(joined)[0])
    inv.check_model_training_only(
        lambda data: lin.validation_run(data, weekday_holidays=True, **settings), joined
    )
