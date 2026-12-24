import numpy as np
import pandas as pd
import pytest

from src.maritime_ml.predictor import (
    PortDwellPredictor,
)


@pytest.fixture
def train():

    return pd.DataFrame({
        "Port": ["A", "A", "B", "B"],
        "Dwell_Hours": [10., 20., 30., 40.],
    })


def test_known_ports(train):

    model = PortDwellPredictor().fit(train)

    result = model.predict(
        pd.DataFrame({"Port": ["A", "B"]})
    )

    np.testing.assert_allclose(
        result, [15., 35.]
    )


def test_unknown_port(train):

    model = PortDwellPredictor().fit(train)

    result = model.predict(
        pd.DataFrame({"Port": ["UNKNOWN"]})
    )

    assert result[0] == 25.0


def test_normalized_port(train):

    model = PortDwellPredictor().fit(train)

    assert model.explain(" a ")["prediction_hours"] == 15


def test_evidence_count(train):

    model = PortDwellPredictor().fit(train)

    assert (
        model.explain("A")["historical_port_records"]
        == 2
    )


def test_invalid_training():

    with pytest.raises(ValueError):

        PortDwellPredictor().fit(
            pd.DataFrame({
                "Port": ["A"],
                "Dwell_Hours": [-1.],
            })
        )


def test_empty_training(train):

    with pytest.raises(ValueError):

        PortDwellPredictor().fit(train.iloc[:0])


def test_unfitted_prediction():

    with pytest.raises(RuntimeError):

        PortDwellPredictor().predict(
            pd.DataFrame({"Port": ["A"]})
        )


def test_uncalibrated_interval(train):

    model = PortDwellPredictor().fit(train)

    with pytest.raises(RuntimeError):

        model.predict_interval(
            pd.DataFrame({"Port": ["A"]})
        )


def test_interval_calibration(train):

    model = PortDwellPredictor().fit(train)

    calibration = pd.DataFrame({
        "Port": ["A"] * 9,
        "Dwell_Hours": np.arange(15., 24.),
    })

    model.calibrate(calibration, alpha=0.10)

    assert model.interval_radius == 8.0


def test_interval_bounds(train):

    model = PortDwellPredictor().fit(train)

    calibration = pd.DataFrame({
        "Port": ["A"] * 9,
        "Dwell_Hours": [100.] * 9,
    })

    model.calibrate(calibration)

    lower, upper = model.predict_interval(
        pd.DataFrame({"Port": ["A"]})
    )

    assert lower[0] == 0
    assert upper[0] == 100


def test_invalid_alpha(train):

    model = PortDwellPredictor().fit(train)

    with pytest.raises(ValueError):

        model.calibrate(train, alpha=0)


def test_insufficient_calibration(train):

    model = PortDwellPredictor().fit(train)

    with pytest.raises(ValueError):

        model.calibrate(train.iloc[:1])


def test_invalid_port_input(train):

    model = PortDwellPredictor().fit(train)

    with pytest.raises(ValueError):

        model.explain(" ")
