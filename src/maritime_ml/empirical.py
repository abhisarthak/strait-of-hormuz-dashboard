import numpy as np

from src.maritime_ml.dataset import TARGET


class EmpiricalDwellModel:

    def __init__(self, pooling_strength=10.0):

        if (
            not np.isfinite(pooling_strength)
            or pooling_strength <= 0
        ):
            raise ValueError("Invalid pooling strength")

        self.pooling_strength = float(
            pooling_strength
        )

    def fit(self, train):

        if train.empty:
            raise ValueError("Empty training data")

        values = train[TARGET].to_numpy(
            dtype=float
        )

        if not np.isfinite(values).all():
            raise ValueError("Non-finite dwell values")

        if (values <= 0).any():
            raise ValueError("Non-positive dwell values")

        frame = train[["Port", TARGET]].copy()

        frame["Port"] = (
            frame["Port"]
            .astype("string")
            .str.strip()
            .str.upper()
        )

        if (
            frame["Port"].isna().any()
            or frame["Port"].eq("").any()
        ):
            raise ValueError("Invalid training ports")

        self.global_values = values.copy()

        self.port_values = {
            str(port): group[TARGET].to_numpy(
                dtype=float
            ).copy()
            for port, group in frame.groupby("Port")
        }

        self.training_records = len(frame)

        return self

    def _validate_port(self, port):

        if not hasattr(self, "global_values"):
            raise RuntimeError("Model not fitted")

        if not isinstance(port, str) or not port.strip():
            raise ValueError("Invalid port")

        return port.strip().upper()

    def local_weight(self, port):

        port = self._validate_port(port)

        n = len(self.port_values.get(port, []))

        return n / (n + self.pooling_strength)

    def sample(self, port, size=5000, seed=42):

        port = self._validate_port(port)

        if (
            isinstance(size, bool)
            or not isinstance(size, (int, np.integer))
            or size <= 0
        ):
            raise ValueError("Invalid sample size")

        rng = np.random.default_rng(seed)

        samples = rng.choice(
            self.global_values,
            size=size,
            replace=True,
        )

        local = self.port_values.get(port)

        if local is not None:

            mask = (
                rng.random(size)
                < self.local_weight(port)
            )

            samples[mask] = rng.choice(
                local,
                size=int(mask.sum()),
                replace=True,
            )

        return samples

    def expected_dwell(self, port):

        port = self._validate_port(port)

        local = self.port_values.get(port)

        global_mean = self.global_values.mean()

        if local is None:
            return float(global_mean)

        w = self.local_weight(port)

        return float(
            w * local.mean()
            + (1 - w) * global_mean
        )

    def summarize(self, port, size=10000, seed=42):

        port = self._validate_port(port)

        values = self.sample(port, size, seed)

        n = len(self.port_values.get(port, []))

        return {
            "Port": port,
            "Historical_Records": n,
            "Training_Records": self.training_records,
            "Pooling_Strength": self.pooling_strength,
            "Local_Weight": self.local_weight(port),
            "Expected_Dwell_Hours":
                self.expected_dwell(port),
            "Sample_Mean_Hours":
                float(values.mean()),
            "SD_Hours":
                float(values.std(ddof=1))
                if size > 1 else 0.0,
            "P10_Hours":
                float(np.quantile(values, 0.10)),
            "P50_Hours":
                float(np.quantile(values, 0.50)),
            "P90_Hours":
                float(np.quantile(values, 0.90)),
            "P95_Hours":
                float(np.quantile(values, 0.95)),
            "Probability_Over24h":
                float((values > 24).mean()),
            "Probability_Over48h":
                float((values > 48).mean()),
            "Samples": size,
            "Seed": seed,
            "Method":
                "Partially pooled empirical"
                if n else "Global empirical fallback",
        }
