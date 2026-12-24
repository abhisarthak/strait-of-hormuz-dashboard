import json

import pytest

from src.maritime_agent.workflow import (
    run_workflow,
)

from src.maritime_agent.retrieval import (
    research_index,
)

from src.maritime_agent.tools import (
    TOOL_REGISTRY,
)


@pytest.fixture(scope="module")
def reference():

    return run_workflow(
        "optimize_recovery_policy",
        {},
    )


def test_tool_population():

    assert len(TOOL_REGISTRY) == 4


def test_reference_policy(reference):

    assert reference["status"] == "optimal"

    assert (
        reference["result"]["decision"]
        ["recommended_policy"]
        == "R76-03-PROP-25-CAP6"
    )


def test_reference_cost(reference):

    assert (
        reference["result"]["decision"]
        ["expected_cost"]
        == pytest.approx(
            7530.123983765411,
            abs=0.01,
        )
    )


def test_workflow_trace(reference):

    assert reference["trace"] == [
        "validate_request",
        "execute_tool",
        "retrieve_evidence",
        "assemble_response",
    ]


def test_human_approval(reference):

    assert reference["requires_human_approval"]

    assert not reference["autonomous_execution"]


def test_evidence_present(reference):

    assert len(reference["evidence"]) > 0


def test_serialization(reference):

    json.dumps(
        reference,
        allow_nan=False,
    )


def test_prediction():

    result = run_workflow(
        "predict_port_dwell",
        {"port": "OMSLL"},
    )

    assert result["status"] == "completed"

    assert (
        result["result"]["prediction_hours"] > 0
    )


def test_empirical():

    result = run_workflow(
        "estimate_dwell_uncertainty",
        {"port": "AEJEA"},
    )

    assert result["status"] == "completed"

    assert (
        result["result"]["Historical_Records"]
        == 46
    )


def test_unknown_port():

    result = run_workflow(
        "estimate_dwell_uncertainty",
        {"port": "UNKNOWN"},
    )

    assert result["status"] == "completed"

    assert (
        result["result"]["Local_Weight"] == 0
    )


def test_custom_simulation():

    result = run_workflow(
        "simulate_disruption",
        {
            "exposure": 0.5,
            "shock_hours": 48,
            "replications": 100,
        },
    )

    assert result["status"] == "completed"

    assert len(result["result"]["policies"]) == 5

    assert (
        result["result"]["scenario"]["exposure"]
        == 0.5
    )


def test_infeasible():

    result = run_workflow(
        "optimize_recovery_policy",
        {
            "maximum_cvar_delay": 0,
            "replications": 100,
        },
    )

    assert result["status"] == "infeasible"

    assert (
        result["result"]["decision"]
        ["recommended_policy"] is None
    )


def test_unsupported_tool():

    result = run_workflow(
        "delete_repository",
        {},
    )

    assert result["status"] == "error"

    assert "execute_tool" not in result["trace"]


@pytest.mark.parametrize("arguments", [
    {"exposure": -1},
    {"shock_hours": -10},
    {"replications": 1000000},
    {"recovery_min": 1, "recovery_max": 0},
])
def test_invalid_simulation(arguments):

    result = run_workflow(
        "simulate_disruption",
        arguments,
    )

    assert result["status"] == "error"


def test_retrieval_sources():

    matches = research_index().search(
        "CVaR recovery budget cost",
        top_k=4,
    )

    assert matches

    assert all(
        item["source"].startswith("docs/")
        for item in matches
    )


def test_retrieval_no_match():

    matches = research_index().search(
        "zzzxxyyqqq"
    )

    assert matches == []


def test_retrieval_empty_query():

    with pytest.raises(ValueError):

        research_index().search(" ")


def test_retrieval_repeatability():

    index = research_index()

    assert (
        index.search("recovery limitations")
        == index.search("recovery limitations")
    )
