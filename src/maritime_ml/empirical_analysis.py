from pathlib import Path

import pandas as pd

from src.maritime_ml.dataset import (
    build_dataset,
    temporal_split,
)

from src.maritime_ml.empirical import (
    EmpiricalDwellModel,
)

from src.maritime_stochastic.network import (
    load_network,
)


def main():

    df = build_dataset()

    train, test, excluded = temporal_split(df)

    network = load_network()

    ports = sorted(
        network["UNLOCODE_Normalised"].unique()
    )

    model = EmpiricalDwellModel(
        pooling_strength=10
    ).fit(train)

    summary = pd.DataFrame([
        model.summarize(
            port,
            size=10000,
            seed=20261224,
        )
        for port in ports
    ])

    sensitivity = pd.DataFrame([
        EmpiricalDwellModel(k)
        .fit(train)
        .summarize(
            port,
            size=10000,
            seed=20261224,
        )
        for k in [1, 5, 10, 20, 50]
        for port in ports
    ])

    out = Path("outputs/ml")
    out.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        out / "empirical_dwell_summary.csv",
        index=False,
    )

    sensitivity.to_csv(
        out / "empirical_pooling_sensitivity.csv",
        index=False,
    )

    print("===== EMPIRICAL DWELL MODEL =====")
    print("Development records:", len(train))
    print("Test records excluded from fitting:", len(test))
    print("Network ports:", len(ports))
    print("Samples per port:", 10000)
    print("Pooling strength:", 10)

    cols = [
        "Port",
        "Historical_Records",
        "Local_Weight",
        "Expected_Dwell_Hours",
        "P50_Hours",
        "P90_Hours",
        "P95_Hours",
        "Probability_Over48h",
    ]

    print("\n===== PORT UNCERTAINTY SUMMARY =====")

    print(
        summary[cols]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== POOLING SENSITIVITY =====")

    print(
        sensitivity.loc[
            sensitivity["Port"].isin([
                "OMSLL",
                "AEJEA",
                "KWSAA",
            ]),
            [
                "Port",
                "Pooling_Strength",
                "Local_Weight",
                "Expected_Dwell_Hours",
                "P95_Hours",
            ],
        ].round(4).to_string(index=False)
    )

    print("\n===== UNSEEN PORT FALLBACK =====")

    print(
        model.summarize(
            "UNKNOWN",
            seed=20261224,
        )
    )

    print("\nEMPIRICAL ANALYSIS COMPLETE")


if __name__ == "__main__":
    main()
