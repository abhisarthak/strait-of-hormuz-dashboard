import math

import numpy as np
import pandas as pd

from src.maritime_ml.dataset import TARGET


class PortDwellPredictor:

    def fit(self, train):

        if train.empty:
            raise ValueError("Empty training population")

        values = train[TARGET].to_numpy(dtype=float)

        if not np.isfinite(values).all():
            raise ValueError("Non-finite dwell observations")

        if (values <= 0).any():
            raise ValueError("Non-positive dwell observations")

        self.global_median = float(
            train[TARGET].median()
        )

        self.port_stats = (
            train.groupby("Port")[TARGET]
            .agg(["median", "count"])
        )

        self.training_records = len(train)

        self.interval_radius = None

        return self

    def predict(self, frame):

        if not hasattr(self, "port_stats"):
            raise RuntimeError("Predictor not fitted")

        ports = (
            frame["Port"]
            .astype("string")
            .str.strip()
            .str.upper()
        )

        return (
            ports.map(self.port_stats["median"])
            .fillna(self.global_median)
            .to_numpy(dtype=float)
        )

    def calibrate(self, calibration, alpha=0.10):

        if not 0 < alpha < 1:
            raise ValueError("Invalid alpha")

        if calibration.empty:
            raise ValueError("Empty calibration population")

        actual = calibration[TARGET].to_numpy(
            dtype=float
        )

        if not np.isfinite(actual).all():
            raise ValueError("Invalid calibration targets")

        residuals = np.abs(
            actual - self.predict(calibration)
        )

        n = len(residuals)

        rank = math.ceil((n + 1) * (1 - alpha))

        if rank > n:
            raise ValueError(
                "Insufficient calibration observations"
            )

        self.interval_radius = float(
            np.sort(residuals)[rank - 1]
        )

        self.alpha = alpha
        self.calibration_records = n

        return self

    def predict_interval(self, frame):

        if self.interval_radius is None:
            raise RuntimeError("Predictor not calibrated")

        prediction = self.predict(frame)

        lower = np.maximum(
            0,
            prediction - self.interval_radius
        )

        upper = prediction + self.interval_radius

        return lower, upper

    def explain(self, port):

        if not hasattr(self, "port_stats"):
            raise RuntimeError("Predictor not fitted")

        if not isinstance(port, str) or not port.strip():
            raise ValueError("Invalid port code")

        port = port.strip().upper()

        known = port in self.port_stats.index

        if known:

            count = int(
                self.port_stats.loc[port, "count"]
            )

            prediction = float(
                self.port_stats.loc[port, "median"]
            )

        else:

            count = 0
            prediction = self.global_median

        result = {
            "port": port,
            "prediction_hours": prediction,
            "historical_port_records": count,
            "training_records": self.training_records,
            "method": (
                "Port Median"
                if known
                else "Global Median Fallback"
            ),
            "evidence_level": (
                "Higher sample support" if count >= 30
                else "Moderate sample support" if count >= 10
                else "Limited sample support" if count > 0
                else "Unseen port"
            ),
        }

        if self.interval_radius is not None:

            result.update({
                "nominal_coverage": 1 - self.alpha,
                "lower_hours": max(
                    0,
                    prediction - self.interval_radius
                ),
                "upper_hours": (
                    prediction + self.interval_radius
                ),
                "calibration_records":
                    self.calibration_records,
            })

        return result
