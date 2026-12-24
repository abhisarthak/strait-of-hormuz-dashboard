import numpy as np

from src.maritime_ml.dataset import (
    build_dataset,
    temporal_split,
    FEATURES,
    TARGET,
    KEYS,
    CUTOFF,
)


def test_population():
    df = build_dataset()

    assert len(df) == 1008
    assert df["IMO"].nunique() == 178
    assert df["Port"].nunique() == 81


def test_unique_calls():
    df = build_dataset()
    assert not df.duplicated(KEYS).any()


def test_valid_targets():
    df = build_dataset()

    assert np.isfinite(df[TARGET]).all()
    assert (df[TARGET] > 0).all()


def test_temporal_separation():
    df = build_dataset()
    train, test, excluded = temporal_split(df)

    assert train["Departure"].max() < CUTOFF
    assert test["Arrival"].min() >= CUTOFF

    assert (
        len(train) + len(test) + len(excluded)
        == len(df)
    )


def test_no_population_overlap():
    df = build_dataset()
    train, test, excluded = temporal_split(df)

    assert set(train.index).isdisjoint(test.index)
    assert set(train.index).isdisjoint(excluded.index)
    assert set(test.index).isdisjoint(excluded.index)


def test_feature_allowlist():
    assert set(FEATURES) == {
        "Port",
        "Service",
        "Flag",
        "Arrival_Hour",
        "Arrival_Weekday",
        "Arrival_Month",
    }


def test_source_reconciliation():
    df = build_dataset()

    assert (df["Source"] == "schedule").sum() == 604
    assert (df["Source"] == "individual").sum() == 404


def test_repeatability():
    assert build_dataset().equals(build_dataset())
