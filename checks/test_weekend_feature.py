"""Checks for the weekend/weekday feature."""

import pandas as pd

import bakery_weekend as weekend
import invariants as inv


def test_weekend_feature(sales):
    features = weekend.weekend_features(sales)
    inv.check_weekend_feature(features, sales)


def test_weekend_feature_uses_date_only(sales):
    inv.check_weekend_feature_date_only(weekend.weekend_features, sales)
