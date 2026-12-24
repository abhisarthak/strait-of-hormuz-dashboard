import math


def diagnose_constraints(result):

    inputs = result["economic_inputs"]

    budget = float(inputs["recovery_budget"])
    risk_limit = float(inputs["maximum_cvar_delay"])

    alternatives = []

    for row in result["policy_comparison"]:

        cost = float(row["Recovery_Cost"])

        risk = float(
            row["CVaR95_Mean_Delay_Hours"]
        )

        if not all(
            math.isfinite(x)
            for x in [cost, risk]
        ):
            raise ValueError("Invalid policy metrics")

        budget_gap = max(0.0, cost - budget)
        risk_gap = max(0.0, risk - risk_limit)

        alternatives.append({
            "policy": row["Policy"],
            "recovery_cost": cost,
            "cvar95_delay_hours": risk,
            "additional_budget_required": budget_gap,
            "additional_risk_tolerance_hours": risk_gap,
            "satisfies_budget": budget_gap == 0,
            "satisfies_risk_limit": risk_gap == 0,
            "requires_human_approval": True,
        })

    return {
        "alternatives": alternatives,
        "constraints_modified": False,
        "interpretation": (
            "Constraint relaxation requirements are "
            "informational, not approved changes."
        ),
    }
