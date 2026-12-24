from dataclasses import dataclass
import math

import numpy as np
import pandas as pd


BASELINE = "R76-00-NONE"

DEFAULT_COSTS = {
    "R76-00-NONE": 0.0,
    "R76-01-FIXED-6H": 3000.0,
    "R76-02-FIXED-12H": 7000.0,
    "R76-03-PROP-25-CAP6": 2000.0,
    "R76-04-PROP-50-CAP12": 5000.0,
}


@dataclass(frozen=True)
class EconomicInputs:

    delay_cost_per_hour: float = 500.0
    recovery_budget: float = 10000.0
    maximum_cvar_delay: float = 35.0
    risk_aversion: float = 0.0

    def __post_init__(self):

        for value in [
            self.delay_cost_per_hour,
            self.recovery_budget,
            self.maximum_cvar_delay,
            self.risk_aversion,
        ]:

            if not math.isfinite(value) or value < 0:
                raise ValueError("Invalid economic input")

        if self.risk_aversion > 1:
            raise ValueError(
                "Risk aversion must be between 0 and 1"
            )


def evaluate_policies(
    risk_summary,
    inputs,
    recovery_costs=None,
):

    costs = (
        DEFAULT_COSTS.copy()
        if recovery_costs is None
        else dict(recovery_costs)
    )

    required = [
        "Policy",
        "Expected_Mean_Delay_Hours",
        "CVaR95_Mean_Delay_Hours",
    ]

    if not set(required).issubset(
        risk_summary.columns
    ):
        raise ValueError("Missing risk summary columns")

    frame = risk_summary[required].copy()

    if frame["Policy"].duplicated().any():
        raise ValueError("Duplicate policy identifiers")

    if set(frame["Policy"]) != set(DEFAULT_COSTS):
        raise ValueError("Unexpected policy population")

    if set(costs) != set(frame["Policy"]):
        raise ValueError("Incomplete recovery costs")

    for value in costs.values():

        if not math.isfinite(value) or value < 0:
            raise ValueError("Invalid recovery cost")

    if costs[BASELINE] != 0:
        raise ValueError("Baseline recovery cost must be zero")

    mean = frame["Expected_Mean_Delay_Hours"]
    tail = frame["CVaR95_Mean_Delay_Hours"]

    values = frame[required[1:]].to_numpy(
        dtype=float
    )

    if not np.isfinite(values).all():
        raise ValueError("Invalid risk values")

    if (values < 0).any():
        raise ValueError("Negative delay")

    if (tail < mean - 1e-9).any():
        raise ValueError("CVaR below expected delay")

    c = inputs.delay_cost_per_hour
    lam = inputs.risk_aversion

    frame["Recovery_Cost"] = (
        frame["Policy"].map(costs)
    )

    frame["Expected_Delay_Cost"] = c * mean

    frame["Expected_Total_Cost"] = (
        frame["Expected_Delay_Cost"]
        + frame["Recovery_Cost"]
    )

    frame["CVaR95_Total_Cost"] = (
        c * tail + frame["Recovery_Cost"]
    )

    frame["Risk_Adjusted_Cost"] = (
        (1 - lam) * frame["Expected_Total_Cost"]
        + lam * frame["CVaR95_Total_Cost"]
    )

    if not np.isfinite(
        frame["Risk_Adjusted_Cost"]
    ).all():
        raise ValueError("Economic calculation overflow")

    baseline = frame.loc[
        frame["Policy"] == BASELINE
    ].iloc[0]

    frame["Avoided_Delay_Hours"] = (
        baseline["Expected_Mean_Delay_Hours"]
        - mean
    )

    frame["Break_Even_Recovery_Cost"] = (
        c * frame["Avoided_Delay_Hours"]
    )

    frame["Expected_Net_Benefit"] = (
        baseline["Expected_Total_Cost"]
        - frame["Expected_Total_Cost"]
    )

    frame["Risk_Adjusted_Net_Benefit"] = (
        baseline["Risk_Adjusted_Cost"]
        - frame["Risk_Adjusted_Cost"]
    )

    frame["Break_Even_Delay_Cost_Per_Hour"] = [
        recovery / avoided
        if avoided > 0 else np.nan
        for recovery, avoided in zip(
            frame["Recovery_Cost"],
            frame["Avoided_Delay_Hours"],
        )
    ]

    frame["Budget_Feasible"] = (
        frame["Recovery_Cost"]
        <= inputs.recovery_budget
    )

    frame["Risk_Feasible"] = (
        tail <= inputs.maximum_cvar_delay
    )

    frame["Feasible"] = (
        frame["Budget_Feasible"]
        & frame["Risk_Feasible"]
    )

    frame["Budget_Shortfall"] = np.maximum(
        0,
        frame["Recovery_Cost"]
        - inputs.recovery_budget,
    )

    frame["Risk_Limit_Excess_Hours"] = np.maximum(
        0,
        tail - inputs.maximum_cvar_delay,
    )

    return frame.sort_values(
        ["Risk_Adjusted_Cost", "Recovery_Cost", "Policy"]
    ).reset_index(drop=True)


def select_policy(
    risk_summary,
    inputs,
    recovery_costs=None,
):

    frame = evaluate_policies(
        risk_summary,
        inputs,
        recovery_costs,
    )

    feasible = frame.loc[frame["Feasible"]]

    if feasible.empty:

        return {
            "status": "infeasible",
            "recommended_policy": None,
            "feasible_policies": 0,
            "reason": (
                "No policy satisfies both budget "
                "and tail-risk constraints."
            ),
        }, frame

    best = feasible.iloc[0]

    result = {
        "status": "optimal",
        "recommended_policy": best["Policy"],
        "feasible_policies": len(feasible),
        "expected_cost": float(
            best["Expected_Total_Cost"]
        ),
        "risk_adjusted_cost": float(
            best["Risk_Adjusted_Cost"]
        ),
        "expected_net_benefit": float(
            best["Expected_Net_Benefit"]
        ),
        "expected_delay_hours": float(
            best["Expected_Mean_Delay_Hours"]
        ),
        "cvar95_delay_hours": float(
            best["CVaR95_Mean_Delay_Hours"]
        ),
        "recovery_cost": float(
            best["Recovery_Cost"]
        ),
        "cost_basis": (
            "Hypothetical USD per assessed port-call "
            "outcome"
        ),
        "method": "Exact finite-policy enumeration",
        "requires_human_approval": True,
    }

    return result, frame
