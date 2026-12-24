from dataclasses import asdict
import json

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


def main():

    network = load_network()

    scenario = Scenario()

    result = simulate(scenario, network)

    summary = summarize(result)

    OUT.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        OUT / "policy_risk_summary.csv",
        index=False,
    )

    replications = pd.DataFrame({
        "Replication": np.arange(
            1, scenario.replications + 1
        ),
        "Affected_Transitions":
            result["affected_counts"],
    })

    for policy, values in (
        result["policies"].items()
    ):

        replications[policy] = values["mean_delay"]

    replications.to_csv(
        OUT / "replication_mean_delays.csv",
        index=False,
    )

    metadata = {
        "scenario": asdict(scenario),
        "network_calls": len(network),
        "vessels":
            int(network["IMO_Normalised"].nunique()),
        "eligible_transitions":
            result["eligible_transitions"],
        "expected_affected_transitions":
            scenario.exposure
            * result["eligible_transitions"],
        "observed_mean_affected_transitions":
            float(result["affected_counts"].mean()),
        "mean_recovery_effectiveness":
            result["mean_effectiveness"],
        "simulated_call_policy_outcomes":
            len(network)
            * scenario.replications
            * len(result["policies"]),
        "interpretation":
            "Conditional stochastic stress test; "
            "not a calibrated geopolitical forecast",
    }

    (OUT / "scenario_metadata.json").write_text(
        json.dumps(metadata, indent=2)
    )

    print("===== STOCHASTIC EXPERIMENT =====")
    print(json.dumps(metadata, indent=2))

    print("\n===== POLICY RISK SUMMARY =====")

    columns = [
        "Policy",
        "Expected_Mean_Delay_Hours",
        "P95_Mean_Delay_Hours",
        "CVaR95_Mean_Delay_Hours",
        "Expected_Call_Share_Over24h_Pct",
        "MC_Standard_Error_Hours",
        "Reduction_Pct",
    ]

    print(
        summary[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== FULL RISK SUMMARY =====")
    print(summary.round(4).to_string(index=False))

    print("\nSTOCHASTIC EXPERIMENT COMPLETE")


if __name__ == "__main__":
    main()
