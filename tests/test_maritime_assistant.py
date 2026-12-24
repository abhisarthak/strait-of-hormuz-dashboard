import pytest

from pydantic import ValidationError

from src.maritime_agent.intent import (
    ManagerIntent,
    extract_intent,
)

from src.maritime_agent.assistant import (
    execute_intent,
    ask_manager_assistant,
)

from src.maritime_agent.brief import (
    generate_brief,
)


def economic_intent(**overrides):

    values = {
        "action": "optimize_recovery_policy",
        "exposure": 0.25,
        "shock_hours": 24,
        "delay_cost_per_hour": 500,
        "recovery_budget": 10000,
        "maximum_cvar_delay": 35,
        "risk_aversion": 0,
    }

    values.update(overrides)

    return ManagerIntent(**values)


@pytest.fixture(scope="module")
def reference():

    return execute_intent(
        economic_intent()
    )


@pytest.fixture(scope="module")
def infeasible():

    return execute_intent(
        economic_intent(
            exposure=0.5,
            delay_cost_per_hour=800,
            recovery_budget=5000,
            maximum_cvar_delay=30,
            risk_aversion=0.25,
        )
    )


def test_reference_decision(reference):

    assert reference["status"] == "optimal"

    assert (
        reference["result"]["decision"]
        ["recommended_policy"]
        == "R76-03-PROP-25-CAP6"
    )


def test_reference_brief(reference):

    brief = generate_brief(reference)

    assert "$7,530.12" in brief
    assert "$2,931.22" in brief
    assert "hypothetical" in brief
    assert "Human approval" in brief


def test_infeasible_decision(infeasible):

    assert infeasible["status"] == "infeasible"

    assert (
        infeasible["result"]["decision"]
        ["recommended_policy"] is None
    )


def test_diagnostics_population(infeasible):

    assert len(
        infeasible["diagnostics"]["alternatives"]
    ) == 5


def test_constraints_unchanged(infeasible):

    assert not infeasible["diagnostics"][
        "constraints_modified"
    ]

    inputs = infeasible["result"]["economic_inputs"]

    assert inputs["recovery_budget"] == 5000
    assert inputs["maximum_cvar_delay"] == 30


def test_constraint_gap_values(infeasible):

    alternatives = {
        row["policy"]: row
        for row in infeasible[
            "diagnostics"
        ]["alternatives"]
    }

    p4 = alternatives["R76-04-PROP-50-CAP12"]
    p2 = alternatives["R76-02-FIXED-12H"]

    assert p4["additional_budget_required"] == 0

    assert p4[
        "additional_risk_tolerance_hours"
    ] == pytest.approx(6.21, abs=0.01)

    assert p2["additional_budget_required"] == 2000


def test_infeasible_brief(infeasible):

    brief = generate_brief(infeasible)

    assert "No feasible policy" in brief
    assert "No constraints have been changed" in brief


def test_missing_financial_parameters():

    result = execute_intent(
        ManagerIntent(
            action="optimize_recovery_policy",
            exposure=0.5,
        )
    )

    assert result["status"] == "clarification"

    assert "recovery_budget" in result[
        "missing_parameters"
    ]


def test_missing_port():

    result = execute_intent(
        ManagerIntent(
            action="predict_port_dwell"
        )
    )

    assert result["status"] == "clarification"


def test_blank_port():

    result = execute_intent(
        ManagerIntent(
            action="predict_port_dwell",
            port=" ",
        )
    )

    assert result["status"] == "clarification"


def test_port_normalization():

    result = execute_intent(
        ManagerIntent(
            action="predict_port_dwell",
            port=" omsll ",
        )
    )

    assert result["status"] == "completed"

    assert result["extracted_arguments"][
        "port"
    ] == "OMSLL"


def test_unsupported():

    result = execute_intent(
        ManagerIntent(action="unsupported")
    )

    assert result["status"] == "unsupported"


def test_research_question():

    result = execute_intent(
        ManagerIntent(action="research_question"),
        question="CVaR recovery budget",
    )

    assert result["status"] == "retrieved"
    assert result["evidence"]


@pytest.mark.parametrize("kwargs", [
    {"exposure": -0.1},
    {"exposure": 1.1},
    {"shock_hours": -1},
    {"shock_hours": 169},
    {"recovery_budget": -1},
    {"risk_aversion": 1.1},
    {"delay_cost_per_hour": float("nan")},
    {"unknown_parameter": 10},
])
def test_invalid_intent(kwargs):

    with pytest.raises(ValidationError):

        ManagerIntent(
            action="optimize_recovery_policy",
            **kwargs,
        )


class MockLLM:

    def with_structured_output(self, schema):

        self.schema = schema

        return self

    def invoke(self, messages):

        return self.schema(
            action="predict_port_dwell",
            port="OMSLL",
        )


def test_mock_llm_pipeline():

    result = ask_manager_assistant(
        "Predict dwell time at OMSLL",
        MockLLM(),
    )

    assert result["status"] == "completed"


@pytest.mark.parametrize("question", [
    "",
    " ",
    "x" * 4001,
])
def test_invalid_question(question):

    with pytest.raises(ValueError):

        extract_intent(
            question,
            MockLLM(),
        )
