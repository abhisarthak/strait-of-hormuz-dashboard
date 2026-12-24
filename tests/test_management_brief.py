import pytest

from src.maritime_agent.workflow import run_workflow
from src.maritime_agent.diagnostics import diagnose_constraints
from src.maritime_agent.brief import generate_brief


@pytest.fixture(scope="module")
def feasible_response():

    return run_workflow(
        "optimize_recovery_policy",
        {
            "exposure": 0.25,
            "shock_hours": 24,
            "delay_cost_per_hour": 500,
            "recovery_budget": 10000,
            "maximum_cvar_delay": 35,
            "risk_aversion": 0,
        },
    )


@pytest.fixture(scope="module")
def infeasible_response():

    response = run_workflow(
        "optimize_recovery_policy",
        {
            "exposure": 0.5,
            "shock_hours": 24,
            "delay_cost_per_hour": 800,
            "recovery_budget": 5000,
            "maximum_cvar_delay": 30,
            "risk_aversion": 0,
        },
    )

    response["diagnostics"] = diagnose_constraints(
        response["result"]
    )

    return response


def test_feasible_status(feasible_response):

    assert feasible_response["status"] == "optimal"


def test_feasible_policy(feasible_response):

    brief = generate_brief(feasible_response)

    assert "R76-03-PROP-25-CAP6" in brief


def test_feasible_financial_values(feasible_response):

    brief = generate_brief(feasible_response)

    assert "$7,530.12" in brief
    assert "$2,931.22" in brief


def test_feasible_scenario(feasible_response):

    brief = generate_brief(feasible_response)

    assert "25.00%" in brief
    assert "24.00 hours" in brief
    assert "$10,000.00" in brief


def test_infeasible_status(infeasible_response):

    assert infeasible_response["status"] == "infeasible"

    brief = generate_brief(infeasible_response)

    assert "No feasible policy" in brief


def test_infeasible_scenario(infeasible_response):

    brief = generate_brief(infeasible_response)

    assert "50.00%" in brief
    assert "$800.00" in brief
    assert "$5,000.00" in brief
    assert "30.00 hours" in brief


def test_all_relaxation_alternatives(infeasible_response):

    brief = generate_brief(infeasible_response)

    alternatives = infeasible_response[
        "diagnostics"
    ]["alternatives"]

    assert len(alternatives) == 5

    for item in alternatives:

        assert item["policy"] in brief


def test_relaxation_values(infeasible_response):

    brief = generate_brief(infeasible_response)

    assert "$2,000.00" in brief
    assert "6.21 hours" in brief
    assert "5.98 hours" in brief


def test_constraints_unchanged(infeasible_response):

    assert not infeasible_response[
        "diagnostics"
    ]["constraints_modified"]

    brief = generate_brief(infeasible_response)

    assert "No constraints have been changed." in brief


def test_reproducibility_assumptions(feasible_response):

    brief = generate_brief(feasible_response)

    assert "Monte Carlo replications: 5000" in brief
    assert "Simulation seed: 20261224" in brief


def test_research_evidence(feasible_response):

    brief = generate_brief(feasible_response)

    assert "## Research evidence" in brief

    for item in feasible_response["evidence"]:

        assert item["source"] in brief
        assert item["chunk_id"] in brief


@pytest.mark.parametrize(
    "fixture_name",
    ["feasible_response", "infeasible_response"],
)
def test_limitations_and_approval(request, fixture_name):

    response = request.getfixturevalue(fixture_name)

    brief = generate_brief(response)

    assert "not realized savings" in brief
    assert "Human approval is required" in brief
    assert "hypothetical USD" in brief


@pytest.mark.parametrize(
    "status",
    ["error", "clarification", "unsupported"],
)
def test_non_decision_responses(status):

    response = {
        "status": status,
        "message": "Additional information required.",
    }

    assert generate_brief(response) == (
        "Additional information required."
    )
