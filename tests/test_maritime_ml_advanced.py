import numpy as np
import pandas as pd
import pytest

from src.maritime_ml.advanced_benchmark import (
    shrinkage_predict,
)


@pytest.fixture
def training_data():

    return pd.DataFrame({
        "Port": ["A", "A", "B", "B"],
        "Dwell_Hours": [10., 20., 30., 40.],
    })


def test_unknown_port_fallback(training_data):

    validation = pd.DataFrame({
        "Port": ["UNKNOWN"]
    })

    result = shrinkage_predict(
        training_data, validation, 5
    )

    assert result[0] == 25.0


def test_zero_shrinkage(training_data):

    validation = pd.DataFrame({
        "Port": ["A", "B"]
    })

    result = shrinkage_predict(
        training_data, validation, 0
    )

    np.testing.assert_allclose(
        result, [15., 35.]
    )


def test_shrinkage_formula(training_data):

    validation = pd.DataFrame({
        "Port": ["A"]
    })

    result = shrinkage_predict(
        training_data, validation, 2
    )

    assert result[0] == 20.0


def test_shrinkage_bounds(training_data):

    validation = pd.DataFrame({
        "Port": ["A", "B"]
    })

    result = shrinkage_predict(
        training_data, validation, 10
    )

    assert 15 <= result[0] <= 25
    assert 25 <= result[1] <= 35


def test_large_shrinkage(training_data):

    validation = pd.DataFrame({
        "Port": ["A", "B"]
    })

    result = shrinkage_predict(
        training_data, validation, 1e9
    )

    np.testing.assert_allclose(
        result, [25., 25.], atol=1e-6
    )
