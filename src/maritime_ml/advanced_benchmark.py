import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.linear_model import QuantileRegressor
from sklearn.ensemble import GradientBoostingRegressor

from src.maritime_ml.dataset import (
    build_dataset,
    temporal_split,
    FEATURES,
    TARGET,
)

from src.maritime_ml.benchmark import (
    preprocessing,
    predict_all,
    score,
    OUT,
    SEED,
)


def shrinkage_predict(train, validation, strength):

    global_median = float(train[TARGET].median())

    stats = train.groupby("Port")[TARGET].agg(
        ["median", "count"]
    )

    adjusted = (
        stats["count"] * stats["median"]
        + strength * global_median
    ) / (stats["count"] + strength)

    return (
        validation["Port"]
        .map(adjusted)
        .fillna(global_median)
        .to_numpy(dtype=float)
    )


def advanced_predictions(train, validation):

    predictions = predict_all(train, validation)

    for strength in [2, 5, 10, 20]:

        predictions[
            f"Shrinkage Median {strength}"
        ] = shrinkage_predict(
            train,
            validation,
            strength,
        )

    estimators = {
        "Quantile Regression": QuantileRegressor(
            quantile=0.5,
            alpha=0.01,
            solver="highs",
        ),

        "Quantile Gradient Boosting":
            GradientBoostingRegressor(
                loss="quantile",
                alpha=0.5,
                n_estimators=150,
                max_depth=2,
                min_samples_leaf=10,
                learning_rate=0.03,
                random_state=SEED,
            ),
    }

    for name, estimator in estimators.items():

        pipeline = Pipeline([
            ("preprocess", preprocessing()),
            ("model", estimator),
        ])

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


def main():

    df = build_dataset()
    dev, test, excluded = temporal_split(df)

    rows = []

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

        assert (
            train["Departure"].max()
            < validation["Arrival"].min()
        )

        predictions = advanced_predictions(
            train,
            validation,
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

    results = pd.DataFrame(rows)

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
                "Validation_Records":
                    g["Records"].sum(),
            }),
            include_groups=False,
        )
        .sort_values("CV_MAE_Hours")
        .reset_index()
    )

    baseline = summary.loc[
        summary["Model"] == "Global Median",
        "CV_MAE_Hours",
    ].iloc[0]

    summary["Improvement_Pct"] = (
        1 - summary["CV_MAE_Hours"] / baseline
    ) * 100

    OUT.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        OUT / "advanced_fold_metrics.csv",
        index=False,
    )

    summary.to_csv(
        OUT / "advanced_model_comparison.csv",
        index=False,
    )

    print("===== ADVANCED BENCHMARK =====")
    print(summary.round(4).to_string(index=False))

    print("\n===== FOLD LEVEL RESULTS =====")
    print(results.round(4).to_string(index=False))

    print("\nSelected candidate:",
          summary.iloc[0]["Model"])

    print("Reserved test records:", len(test))
    print("FINAL TEST NOT EVALUATED")


if __name__ == "__main__":
    main()
