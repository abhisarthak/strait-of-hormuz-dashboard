import numpy as np
import pandas as pd
import pytest

from src.maritime_ml.empirical import (
    EmpiricalDwellModel,
)


@pytest.fixture
def train():

    return pd.DataFrame({
        "Port": ["A", "A", "B", "B"],
        "Dwell_Hours": [10., 20., 30., 40.],
    })


@pytest.fixture
def model(train):

    return EmpiricalDwellModel(10).fit(train)


def test_local_weight(model):

    assert model.local_weight("A") == pytest.approx(
        2 / 12
    )


def test_unknown_weight(model):

    assert model.local_weight("UNKNOWN") == 0


def test_exact_expected_value(model):

    expected = (2 / 12) * 15 + (10 / 12) * 25

    assert model.expected_dwell("A") == pytest.approx(
        expected
    )


def test_global_fallback(model):

    assert model.expected_dwell("UNKNOWN") == 25


def test_reproducibility(model):

    np.testing.assert_array_equal(
        model.sample("A", 1000, 42),
        model.sample("A", 1000, 42),
    )


def test_empirical_support(model):

    values = model.sample("A", 10000)

    assert set(values).issubset(
        {10., 20., 30., 40.}
    )


def test_sample_mean(model):

    values = model.sample("A", 100000)

    assert values.mean() == pytest.approx(
        model.expected_dwell("A"),
        abs=0.2,
    )


def test_quantile_order(model):

    result = model.summarize("A")

    assert (
        result["P10_Hours"]
        <= result["P50_Hours"]
        <= result["P90_Hours"]
        <= result["P95_Hours"]
    )


def test_probability_bounds(model):

    result = model.summarize("A")

    assert (
        0 <= result["Probability_Over48h"]
        <= result["Probability_Over24h"]
        <= 1
    )


def test_port_normalization(model):

    assert model.expected_dwell(" a ") == (
        model.expected_dwell("A")
    )


def test_pooling_strength(train):

    weak = EmpiricalDwellModel(1).fit(train)

    strong = EmpiricalDwellModel(100).fit(train)

    assert (
        weak.local_weight("A")
        > strong.local_weight("A")
    )


@pytest.mark.parametrize(
    "strength", [0, -1, float("nan"), float("inf")]
)
def test_invalid_strength(strength):

    with pytest.raises(ValueError):
        EmpiricalDwellModel(strength)


def test_invalid_target(train):

    train.loc[0, "Dwell_Hours"] = -1

    with pytest.raises(ValueError):
        EmpiricalDwellModel().fit(train)


def test_invalid_size(model):

    with pytest.raises(ValueError):
        model.sample("A", 0)


def test_unfitted_model():

    with pytest.raises(RuntimeError):
        EmpiricalDwellModel().sample("A")


def test_invalid_port(model):

    with pytest.raises(ValueError):
        model.sample(" ")


def test_empty_training(train):

    with pytest.raises(ValueError):
        EmpiricalDwellModel().fit(train.iloc[:0])
