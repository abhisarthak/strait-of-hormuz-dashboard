import json

import pytest

from src.maritime_agent.generation import (
    generate_explanation,
)

from src.maritime_agent.assistant import (
    execute_intent,
)

from src.maritime_agent.intent import (
    ManagerIntent,
)


class MockLLM:

    def __init__(self, citation_ids):

        self.citation_ids = citation_ids
        self.calls = 0

    def with_structured_output(self, schema):

        self.schema = schema

        return self

    def invoke(self, messages):

        self.calls += 1

        self.payload = json.loads(
            messages[-1][1]
        )

        return self.schema(
            explanation=(
                "The recommendation depends on "
                "the modeled assumptions."
            ),
            citation_ids=self.citation_ids,
        )


@pytest.fixture(scope="module")
def reference():

    return execute_intent(
        ManagerIntent(
            action="optimize_recovery_policy",
            exposure=0.25,
            shock_hours=24,
            delay_cost_per_hour=500,
            recovery_budget=10000,
            maximum_cvar_delay=35,
            risk_aversion=0,
        )
    )


def test_valid_citation(reference):

    citation = reference["evidence"][0]["chunk_id"]

    result = generate_explanation(
        "Explain the recommendation",
        reference,
        MockLLM([citation]),
    )

    assert result["status"] == "generated"
    assert result["citation_ids"] == [citation]


def test_fabricated_citation(reference):

    result = generate_explanation(
        "Explain the recommendation",
        reference,
        MockLLM(["nonexistent-document:99"]),
    )

    assert result["status"] == "invalid_citations"
    assert result["citation_ids"] == []


def test_empty_citations(reference):

    result = generate_explanation(
        "Explain the recommendation",
        reference,
        MockLLM([]),
    )

    assert result["status"] == "invalid_citations"


def test_mixed_citations(reference):

    citation = reference["evidence"][0]["chunk_id"]

    result = generate_explanation(
        "Explain the recommendation",
        reference,
        MockLLM([citation, "fake:99"]),
    )

    assert result["status"] == "invalid_citations"


def test_no_evidence():

    llm = MockLLM([])

    result = generate_explanation(
        "Explain the result",
        {"status": "completed", "evidence": []},
        llm,
    )

    assert result["status"] == "insufficient_evidence"
    assert llm.calls == 0


def test_analytical_payload(reference):

    citation = reference["evidence"][0]["chunk_id"]

    llm = MockLLM([citation])

    generate_explanation(
        "Explain the recommendation",
        reference,
        llm,
    )

    decision = llm.payload["result"]["decision"]

    assert decision["recommended_policy"] == (
        "R76-03-PROP-25-CAP6"
    )

    assert decision["expected_cost"] == pytest.approx(
        7530.123983765411
    )


def test_original_result_unchanged(reference):

    before = json.dumps(
        reference,
        sort_keys=True,
    )

    citation = reference["evidence"][0]["chunk_id"]

    generate_explanation(
        "Explain the recommendation",
        reference,
        MockLLM([citation]),
    )

    after = json.dumps(
        reference,
        sort_keys=True,
    )

    assert before == after


def test_research_generation():

    response = execute_intent(
        ManagerIntent(action="research_question"),
        question="Explain CVaR recovery budget",
    )

    citation = response["evidence"][0]["chunk_id"]

    result = generate_explanation(
        "Explain CVaR",
        response,
        MockLLM([citation]),
    )

    assert result["status"] == "generated"
