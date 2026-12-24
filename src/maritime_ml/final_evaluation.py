import json

import numpy as np
import pandas as pd

from sklearn.model_selection import GroupKFold

from src.maritime_ml.dataset import (
    build_dataset,
    temporal_split,
    TARGET,
)

from src.maritime_ml.benchmark import (
    score,
    OUT,
)

from src.maritime_ml.predictor import (
    PortDwellPredictor,
)


def main():

    df = build_dataset()
    dev, test, excluded = temporal_split(df)

    assert len(dev) == 796
    assert len(test) == 202
    assert len(excluded) == 10

    OUT.mkdir(parents=True, exist_ok=True)

    # Final model was selected before test evaluation.
    model = PortDwellPredictor().fit(dev)

    predicted = model.predict(test)

    baseline = np.full(
        len(test),
        dev[TARGET].median(),
    )

    rows = []

    for name, values in [
        ("Global Median", baseline),
        ("Port Median", predicted),
    ]:

        rows.append({
            "Model": name,
            **score(test[TARGET], values),
        })

    comparison = pd.DataFrame(rows)

    base_mae = comparison.loc[
        comparison["Model"] == "Global Median",
        "MAE_Hours",
    ].iloc[0]

    comparison["Improvement_Pct"] = (
        1 - comparison["MAE_Hours"] / base_mae
    ) * 100

    print("===== FINAL CHRONOLOGICAL TEST =====")
    print(comparison.round(4).to_string(index=False))

    comparison.to_csv(
        OUT / "final_test_metrics.csv",
        index=False,
    )

    # Generalization to previously unseen vessels.
    unseen = ~test["IMO"].isin(dev["IMO"])

    subgroup_rows = []

    for name, mask in [
        ("Seen Vessel", ~unseen),
        ("Unseen Vessel", unseen),
    ]:

        if mask.any():

            subgroup_rows.append({
                "Group": name,
                "Vessels": test.loc[
                    mask, "IMO"
                ].nunique(),
                **score(
                    test.loc[mask, TARGET],
                    predicted[mask.to_numpy()],
                ),
            })

    subgroup = pd.DataFrame(subgroup_rows)

    print("\n===== VESSEL GENERALIZATION =====")
    print(subgroup.round(4).to_string(index=False))

    subgroup.to_csv(
        OUT / "vessel_generalization.csv",
        index=False,
    )

    # Source-level robustness.
    source_rows = []

    for source in sorted(test["Source"].unique()):

        mask = test["Source"] == source

        source_rows.append({
            "Source": source,
            **score(
                test.loc[mask, TARGET],
                predicted[mask.to_numpy()],
            ),
        })

    source_metrics = pd.DataFrame(source_rows)

    print("\n===== SOURCE ROBUSTNESS =====")
    print(source_metrics.round(4).to_string(index=False))

    source_metrics.to_csv(
        OUT / "source_test_metrics.csv",
        index=False,
    )

    # Independent grouped validation within development.
    grouped_rows = []

    splitter = GroupKFold(n_splits=5)

    for fold, (tr, va) in enumerate(
        splitter.split(
            dev,
            groups=dev["IMO"],
        ),
        start=1,
    ):

        train_fold = dev.iloc[tr]
        valid_fold = dev.iloc[va]

        assert set(train_fold["IMO"]).isdisjoint(
            valid_fold["IMO"]
        )

        fold_model = PortDwellPredictor().fit(
            train_fold
        )

        fold_prediction = fold_model.predict(
            valid_fold
        )

        fold_baseline = np.full(
            len(valid_fold),
            train_fold[TARGET].median(),
        )

        for name, values in [
            ("Global Median", fold_baseline),
            ("Port Median", fold_prediction),
        ]:

            grouped_rows.append({
                "Fold": fold,
                "Model": name,
                **score(
                    valid_fold[TARGET],
                    values,
                ),
            })

    grouped = pd.DataFrame(grouped_rows)

    print("\n===== GROUPED VESSEL VALIDATION =====")
    print(grouped.round(4).to_string(index=False))

    grouped.to_csv(
        OUT / "grouped_vessel_validation.csv",
        index=False,
    )

    # Chronological split-conformal calibration.
    calibration_cutoff = dev["Arrival"].quantile(
        0.75
    )

    proper_train = dev[
        dev["Departure"] < calibration_cutoff
    ]

    calibration = dev[
        dev["Arrival"] >= calibration_cutoff
    ]

    assert (
        proper_train["Departure"].max()
        < calibration["Arrival"].min()
    )

    assert (
        calibration["Departure"].max()
        < test["Arrival"].min()
    )

    interval_model = (
        PortDwellPredictor()
        .fit(proper_train)
        .calibrate(calibration, alpha=0.10)
    )

    lower, upper = interval_model.predict_interval(
        test
    )

    actual = test[TARGET].to_numpy(dtype=float)

    covered = (
        (actual >= lower)
        & (actual <= upper)
    )

    interval_summary = {
        "proper_training_records": len(proper_train),
        "calibration_records": len(calibration),
        "calibration_boundary_exclusions": (
            len(dev) - len(proper_train)
            - len(calibration)
        ),
        "test_records": len(test),
        "nominal_coverage_pct": 90.0,
        "observed_coverage_pct": float(
            covered.mean() * 100
        ),
        "interval_radius_hours":
            interval_model.interval_radius,
        "mean_interval_width_hours": float(
            (upper - lower).mean()
        ),
        "interval_model_test_mae_hours": float(
            np.abs(
                actual - interval_model.predict(test)
            ).mean()
        ),
    }

    print("\n===== PREDICTION UNCERTAINTY =====")
    print(json.dumps(interval_summary, indent=2))

    with open(
        OUT / "prediction_interval_metrics.json",
        "w",
    ) as f:

        json.dump(interval_summary, f, indent=2)

    # Demonstrate the future agent tool interface.
    common_port = proper_train["Port"].mode().iloc[0]

    print("\n===== PREDICTION TOOL DEMO =====")

    print(json.dumps(
        interval_model.explain(common_port),
        indent=2,
    ))

    print("\n===== UNKNOWN PORT FALLBACK =====")

    print(json.dumps(
        interval_model.explain("UNKNOWN"),
        indent=2,
    ))

    print("\nFINAL EVALUATION COMPLETE")


if __name__ == "__main__":
    main()
