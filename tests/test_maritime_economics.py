from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from src.maritime_economics.decision import (
    BASELINE,
    DEFAULT_COSTS,
    EconomicInputs,
    evaluate_policies,
    select_policy,
)


P2 = "R76-02-FIXED-12H"
P3 = "R76-03-PROP-25-CAP6"
P4 = "R76-04-PROP-50-CAP12"


@pytest.fixture
def risk():

    return pd.DataFrame({
        "Policy": list(DEFAULT_COSTS),
        "Expected_Mean_Delay_Hours": [
            20.9227, 10.2501, 4.8581,
            11.0602, 5.7015,
        ],
        "CVaR95_Mean_Delay_Hours": [
            32.6025, 21.2639, 12.9511,
            21.4716, 13.4400,
        ],
    })


def test_reference_optimum(risk):

    result, _ = select_policy(
        risk, EconomicInputs()
    )

    assert result["recommended_policy"] == P3
    assert result["expected_cost"] == pytest.approx(
        7530.10
    )


def test_zero_budget(risk):

    result, _ = select_policy(
        risk,
        EconomicInputs(recovery_budget=0),
    )

    assert result["recommended_policy"] == BASELINE


def test_risk_constraint(risk):

    result, _ = select_policy(
        risk,
        EconomicInputs(maximum_cvar_delay=13),
    )

    assert result["recommended_policy"] == P2


def test_infeasible_decision(risk):

    result, _ = select_policy(
        risk,
        EconomicInputs(maximum_cvar_delay=10),
    )

    assert result["status"] == "infeasible"
    assert result["recommended_policy"] is None


def test_joint_constraints(risk):

    result, _ = select_policy(
        risk,
        EconomicInputs(
            recovery_budget=5000,
            maximum_cvar_delay=15,
        ),
    )

    assert result["recommended_policy"] == P4


def test_zero_delay_cost(risk):

    result, _ = select_policy(
        risk,
        EconomicInputs(delay_cost_per_hour=0),
    )

    assert result["recommended_policy"] == BASELINE


def test_risk_neutral_objective(risk):

    frame = evaluate_policies(
        risk, EconomicInputs()
    )

    np.testing.assert_allclose(
        frame["Risk_Adjusted_Cost"],
        frame["Expected_Total_Cost"],
    )


def test_full_risk_aversion(risk):

    frame = evaluate_policies(
        risk,
        EconomicInputs(risk_aversion=1),
    )

    np.testing.assert_allclose(
        frame["Risk_Adjusted_Cost"],
        frame["CVaR95_Total_Cost"],
    )


def test_risk_objective_monotonicity(risk):

    low = evaluate_policies(
        risk, EconomicInputs()
    ).set_index("Policy")

    high = evaluate_policies(
        risk,
        EconomicInputs(risk_aversion=1),
    ).set_index("Policy").loc[low.index]

    assert (
        high["Risk_Adjusted_Cost"]
        >= low["Risk_Adjusted_Cost"]
    ).all()


def test_break_even_identity(risk):

    frame = evaluate_policies(
        risk, EconomicInputs()
    )

    np.testing.assert_allclose(
        frame["Expected_Net_Benefit"],
        frame["Break_Even_Recovery_Cost"]
        - frame["Recovery_Cost"],
    )


def test_exact_optimality(risk):

    result, frame = select_policy(
        risk, EconomicInputs()
    )

    optimum = frame.loc[
        frame["Feasible"],
        "Risk_Adjusted_Cost",
    ].min()

    assert result["risk_adjusted_cost"] == optimum


def test_human_approval_required(risk):

    result, _ = select_policy(
        risk, EconomicInputs()
    )

    assert result["requires_human_approval"]


def test_missing_cost(risk):

    costs = DEFAULT_COSTS.copy()
    costs.pop(P2)

    with pytest.raises(ValueError):

        select_policy(
            risk, EconomicInputs(), costs
        )


def test_negative_recovery_cost(risk):

    costs = DEFAULT_COSTS.copy()
    costs[P2] = -1

    with pytest.raises(ValueError):

        select_policy(
            risk, EconomicInputs(), costs
        )


def test_invalid_risk_values(risk):

    risk.loc[
        0, "CVaR95_Mean_Delay_Hours"
    ] = -1

    with pytest.raises(ValueError):

        select_policy(risk, EconomicInputs())


def test_duplicate_policy(risk):

    duplicate = pd.concat(
        [risk, risk.iloc[:1]],
        ignore_index=True,
    )

    with pytest.raises(ValueError):

        select_policy(
            duplicate, EconomicInputs()
        )


@pytest.mark.parametrize("kwargs", [
    {"delay_cost_per_hour": -1},
    {"recovery_budget": -1},
    {"maximum_cvar_delay": -1},
    {"risk_aversion": -0.1},
    {"risk_aversion": 1.1},
    {"delay_cost_per_hour": float("nan")},
    {"recovery_budget": float("inf")},
])
def test_invalid_inputs(kwargs):

    with pytest.raises(ValueError):

        EconomicInputs(**kwargs)
