from dataclasses import replace

import numpy as np
import pandas as pd

from src.maritime_stochastic.network import (
    load_network,
    OUT,
)

from src.maritime_stochastic.engine import (
    Scenario,
    simulate,
)

from src.maritime_stochastic.risk import summarize


P2 = "R76-02-FIXED-12H"


def evaluate(network, scenario, experiment):

    result = simulate(scenario, network)

    summary = summarize(result)

    summary.insert(0, "Experiment", experiment)

    summary["Exposure"] = scenario.exposure
    summary["Shock_Hours"] = scenario.shock_hours
    summary["Seed"] = scenario.seed
    summary["Recovery_Min"] = scenario.recovery_min
    summary["Recovery_Max"] = scenario.recovery_max

    summary["Vessel_Correlation"] = (
        scenario.vessel_correlation
    )

    summary["Shared_Severity"] = (
        scenario.shared_severity
    )

    summary["Observed_Affected_Transitions"] = (
        result["affected_counts"].mean()
    )

    return summary


def main():

    network = load_network()

    base = Scenario()

    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Monte Carlo convergence
    convergence = pd.concat([
        evaluate(
            network,
            replace(base, replications=n),
            "Convergence",
        )
        for n in [
            100, 500, 1000,
            2500, 5000, 10000,
        ]
    ], ignore_index=True)

    convergence.to_csv(
        OUT / "convergence_analysis.csv",
        index=False,
    )

    print("===== MONTE CARLO CONVERGENCE =====")

    cols = [
        "Replications",
        "Expected_Mean_Delay_Hours",
        "P95_Mean_Delay_Hours",
        "CVaR95_Mean_Delay_Hours",
        "MC_Standard_Error_Hours",
    ]

    print(
        convergence.loc[
            convergence["Policy"] == P2,
            cols,
        ].round(4).to_string(index=False)
    )

    # 2. Independent seed robustness
    seeds = [
        20261224,
        20261225,
        20261226,
        20261227,
        20261228,
    ]

    seed_results = pd.concat([
        evaluate(
            network,
            replace(base, seed=seed),
            "Seed robustness",
        )
        for seed in seeds
    ], ignore_index=True)

    seed_results.to_csv(
        OUT / "seed_robustness.csv",
        index=False,
    )

    seed_summary = (
        seed_results.groupby("Policy")
        .agg(
            Mean_Delay=(
                "Expected_Mean_Delay_Hours",
                "mean",
            ),
            Between_Seed_SD=(
                "Expected_Mean_Delay_Hours",
                "std",
            ),
            Minimum=(
                "Expected_Mean_Delay_Hours",
                "min",
            ),
            Maximum=(
                "Expected_Mean_Delay_Hours",
                "max",
            ),
        )
        .reset_index()
    )

    seed_summary.to_csv(
        OUT / "seed_robustness_summary.csv",
        index=False,
    )

    print("\n===== SEED ROBUSTNESS =====")

    print(
        seed_summary.round(4)
        .to_string(index=False)
    )

    # 3. Exposure and shock severity
    grid = pd.concat([
        evaluate(
            network,
            replace(
                base,
                exposure=exposure,
                shock_hours=shock,
            ),
            "Disruption sensitivity",
        )
        for exposure in [0.10, 0.25, 0.50, 1.00]
        for shock in [6, 12, 24, 48]
    ], ignore_index=True)

    grid.to_csv(
        OUT / "disruption_sensitivity.csv",
        index=False,
    )

    print("\n===== P2 EXPECTED DELAY GRID =====")

    print(
        grid.loc[grid["Policy"] == P2]
        .pivot(
            index="Exposure",
            columns="Shock_Hours",
            values="Expected_Mean_Delay_Hours",
        )
        .round(4)
        .to_string()
    )

    print("\n===== P2 CVAR95 GRID =====")

    print(
        grid.loc[grid["Policy"] == P2]
        .pivot(
            index="Exposure",
            columns="Shock_Hours",
            values="CVaR95_Mean_Delay_Hours",
        )
        .round(4)
        .to_string()
    )

    # 4. Recovery effectiveness
    recovery = pd.concat([
        evaluate(
            network,
            replace(
                base,
                recovery_min=low,
                recovery_max=high,
            ),
            "Recovery effectiveness",
        )
        for low, high in [
            (0.00, 0.00),
            (0.25, 0.75),
            (0.50, 1.00),
            (1.00, 1.00),
        ]
    ], ignore_index=True)

    recovery.to_csv(
        OUT / "recovery_sensitivity.csv",
        index=False,
    )

    print("\n===== RECOVERY EFFECTIVENESS =====")

    print(
        recovery.loc[
            recovery["Policy"] == P2,
            [
                "Recovery_Min",
                "Recovery_Max",
                "Expected_Mean_Delay_Hours",
                "CVaR95_Mean_Delay_Hours",
                "Reduction_Pct",
            ],
        ].round(4).to_string(index=False)
    )

    # 5. Within-vessel dependence
    correlation = pd.concat([
        evaluate(
            network,
            replace(
                base,
                vessel_correlation=rho,
            ),
            "Vessel dependence",
        )
        for rho in [0, 0.25, 0.50, 0.75, 1.00]
    ], ignore_index=True)

    correlation.to_csv(
        OUT / "correlation_sensitivity.csv",
        index=False,
    )

    print("\n===== VESSEL DEPENDENCE =====")

    print(
        correlation.loc[
            correlation["Policy"] == P2,
            [
                "Vessel_Correlation",
                "Expected_Mean_Delay_Hours",
                "SD_Mean_Delay_Hours",
                "P95_Mean_Delay_Hours",
                "CVaR95_Mean_Delay_Hours",
            ],
        ].round(4).to_string(index=False)
    )

    # 6. Common-event severity dependence
    severity = pd.concat([
        evaluate(
            network,
            replace(
                base,
                shared_severity=shared,
            ),
            "Severity dependence",
        )
        for shared in [False, True]
    ], ignore_index=True)

    severity.to_csv(
        OUT / "severity_dependence.csv",
        index=False,
    )

    print("\n===== SEVERITY DEPENDENCE =====")

    print(
        severity.loc[
            severity["Policy"] == P2,
            [
                "Shared_Severity",
                "Expected_Mean_Delay_Hours",
                "SD_Mean_Delay_Hours",
                "CVaR95_Mean_Delay_Hours",
            ],
        ].round(4).to_string(index=False)
    )

    combined = pd.concat([
        convergence,
        seed_results,
        grid,
        recovery,
        correlation,
        severity,
    ], ignore_index=True)

    combined.to_csv(
        OUT / "all_sensitivity_results.csv",
        index=False,
    )

    total = int(
        combined["Replications"].sum()
        * len(network)
    )

    print("\n===== EXPERIMENTAL COVERAGE =====")
    print("Policy configurations:", len(combined))
    print("Simulated call-policy outcomes:", total)

    print("\nSENSITIVITY ANALYSIS COMPLETE")


if __name__ == "__main__":
    main()
