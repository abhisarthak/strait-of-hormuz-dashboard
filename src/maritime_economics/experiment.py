from dataclasses import asdict
from itertools import product
from pathlib import Path
import json

import pandas as pd

from src.maritime_economics.decision import (
    EconomicInputs,
    select_policy,
)


ROOT = Path(__file__).resolve().parents[2]

SOURCE = (
    ROOT / "outputs/stochastic/policy_risk_summary.csv"
)

OUT = ROOT / "outputs/economics"


def main():

    risk = pd.read_csv(SOURCE)

    OUT.mkdir(parents=True, exist_ok=True)

    inputs = EconomicInputs()

    result, comparison = select_policy(
        risk, inputs
    )

    comparison.to_csv(
        OUT / "reference_policy_economics.csv",
        index=False,
    )

    with open(
        OUT / "reference_decision.json", "w"
    ) as f:

        json.dump({
            "inputs": asdict(inputs),
            "decision": result,
            "financial_assumptions": "Hypothetical",
            "scenario_source": str(
                SOURCE.relative_to(ROOT)
            ),
        }, f, indent=2, allow_nan=False)

    print("===== REFERENCE ECONOMIC DECISION =====")

    print(json.dumps(result, indent=2))

    cols = [
        "Policy",
        "Recovery_Cost",
        "Expected_Total_Cost",
        "CVaR95_Total_Cost",
        "Expected_Net_Benefit",
        "Break_Even_Recovery_Cost",
        "Feasible",
    ]

    print("\n===== POLICY ECONOMICS =====")

    print(
        comparison[cols]
        .round(4)
        .to_string(index=False)
    )

    rows = []

    for cost, budget, limit, aversion in product(
        [100, 250, 500, 1000, 2000],
        [0, 2000, 5000, 7000, 10000],
        [10, 15, 25, 35, 50],
        [0, 0.25, 0.50, 0.75, 1.0],
    ):

        scenario = EconomicInputs(
            delay_cost_per_hour=cost,
            recovery_budget=budget,
            maximum_cvar_delay=limit,
            risk_aversion=aversion,
        )

        decision, _ = select_policy(
            risk, scenario
        )

        rows.append({
            **asdict(scenario),
            **decision,
        })

    sensitivity = pd.DataFrame(rows)

    sensitivity.to_csv(
        OUT / "economic_sensitivity.csv",
        index=False,
    )

    assert len(sensitivity) == 625

    print("\n===== ECONOMIC SENSITIVITY =====")
    print("Decision configurations:", len(sensitivity))
    print("Policy evaluations:", len(sensitivity) * 5)

    print("\n===== DECISION STATUS =====")

    print(
        sensitivity["status"]
        .value_counts()
        .to_string()
    )

    print("\n===== POLICY SELECTION FREQUENCY =====")

    print(
        sensitivity["recommended_policy"]
        .fillna("INFEASIBLE")
        .value_counts()
        .to_string()
    )

    print("\n===== BREAK-EVEN ANALYSIS =====")

    print(
        comparison[[
            "Policy",
            "Avoided_Delay_Hours",
            "Break_Even_Recovery_Cost",
            "Break_Even_Delay_Cost_Per_Hour",
        ]].round(4).to_string(index=False)
    )

    print("\nECONOMIC EXPERIMENT COMPLETE")


if __name__ == "__main__":
    main()
