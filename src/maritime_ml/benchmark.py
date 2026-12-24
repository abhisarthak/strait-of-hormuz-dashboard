from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.base import clone

from xgboost import XGBRegressor

from src.maritime_ml.dataset import (
    build_dataset,
    temporal_split,
    FEATURES,
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES,
    TARGET,
)


SEED = 42

OUT = (
    Path(__file__).resolve().parents[2]
    / "outputs"
    / "ml"
)


def preprocessing():

    categorical = Pipeline([
        ("impute", SimpleImputer(
            strategy="most_frequent"
        )),
        ("encode", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False,
        )),
    ])

    numerical = Pipeline([
        ("impute", SimpleImputer(
            strategy="median"
        )),
        ("scale", StandardScaler()),
    ])

    return ColumnTransformer([
        (
            "categorical",
            categorical,
            CATEGORICAL_FEATURES,
        ),
        (
            "numerical",
            numerical,
            NUMERICAL_FEATURES,
        ),
    ])


def models():

    estimators = {
        "Ridge": Ridge(alpha=10.0),

        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            max_depth=8,
            min_samples_leaf=8,
            random_state=SEED,
            n_jobs=2,
        ),

        "XGBoost": XGBRegressor(
            n_estimators=200,
            max_depth=3,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=10,
            objective="reg:squarederror",
            random_state=SEED,
            n_jobs=2,
        ),
    }

    return {
        name: Pipeline([
            ("preprocess", preprocessing()),
            ("model", estimator),
        ])
        for name, estimator in estimators.items()
    }


def predict_all(train, validation):

    median = float(train[TARGET].median())

    port_medians = (
        train.groupby("Port")[TARGET]
        .median()
    )

    predictions = {
        "Global Median": np.full(
            len(validation),
            median,
        ),
        "Port Median": (
            validation["Port"]
            .map(port_medians)
            .fillna(median)
            .to_numpy(dtype=float)
        ),
    }

    for name, pipeline in models().items():

        pipeline.fit(
            train[FEATURES],
            train[TARGET],
        )

        predictions[name] = pipeline.predict(
            validation[FEATURES]
        )

    return {
        name: np.maximum(
            np.asarray(values, dtype=float),
            0.0,
        )
        for name, values in predictions.items()
    }


def score(actual, predicted):

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    if not np.isfinite(predicted).all():
        raise ValueError("Invalid predictions")

    error = predicted - actual

    return {
        "MAE_Hours": mean_absolute_error(
            actual, predicted
        ),
        "RMSE_Hours": np.sqrt(
            mean_squared_error(actual, predicted)
        ),
        "Bias_Hours": float(error.mean()),
        "Within_12h_Pct": float(
            (np.abs(error) <= 12).mean() * 100
        ),
        "Records": len(actual),
    }


def development_validation(dev):

    rows = []

    # Expanding chronological validation.
    for fold, (lo, hi) in enumerate([
        (0.40, 0.60),
        (0.60, 0.80),
        (0.80, 1.00),
    ], start=1):

        start = dev["Arrival"].quantile(lo)
        end = dev["Arrival"].quantile(hi)

        train = dev[
            dev["Departure"] < start
        ]

        validation = dev[
            (dev["Arrival"] >= start)
            & (
                (dev["Arrival"] < end)
                if hi < 1
                else (dev["Arrival"] <= end)
            )
        ]

        assert len(train) > 0
        assert len(validation) > 0

        assert (
            train["Departure"].max()
            < validation["Arrival"].min()
        )

        predictions = predict_all(
            train, validation
        )

        for name, predicted in predictions.items():

            rows.append({
                "Fold": fold,
                "Model": name,
                **score(
                    validation[TARGET],
                    predicted,
                ),
            })

    return pd.DataFrame(rows)


def main():

    df = build_dataset()
    dev, test, excluded = temporal_split(df)

    assert len(df) == 1008

    print("===== DATA SPLIT =====")
    print("Development:", len(dev))
    print("Reserved test:", len(test))
    print("Boundary exclusions:", len(excluded))

    results = development_validation(dev)

    summary = (
        results.groupby("Model")
        .apply(
            lambda g: pd.Series({
                "CV_MAE_Hours": np.average(
                    g["MAE_Hours"],
                    weights=g["Records"],
                ),
                "CV_RMSE_Hours": np.sqrt(
                    np.average(
                        g["RMSE_Hours"] ** 2,
                        weights=g["Records"],
                    )
                ),
                "Validation_Records": g["Records"].sum(),
            }),
            include_groups=False,
        )
        .sort_values("CV_MAE_Hours")
        .reset_index()
    )

    OUT.mkdir(
        parents=True,
        exist_ok=True,
    )

    results.to_csv(
        OUT / "development_fold_metrics.csv",
        index=False,
    )

    summary.to_csv(
        OUT / "development_model_comparison.csv",
        index=False,
    )

    print("\n===== FOLD RESULTS =====")
    print(results.round(4).to_string(index=False))

    print("\n===== MODEL COMPARISON =====")
    print(summary.round(4).to_string(index=False))

    print("\nSelected candidate:",
          summary.iloc[0]["Model"])

    print("\nFINAL TEST NOT EVALUATED")


if __name__ == "__main__":
    main()
