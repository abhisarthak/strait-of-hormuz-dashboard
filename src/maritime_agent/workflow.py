from typing import TypedDict, Any

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from src.maritime_agent.tools import (
    TOOL_REGISTRY,
)

from src.maritime_agent.retrieval import (
    retrieve_research_evidence,
)


class AgentState(TypedDict, total=False):

    question: str
    tool_name: str
    arguments: dict[str, Any]
    analytical_result: dict
    evidence: list[dict]
    error: str | None
    status: str
    response: dict
    trace: list[str]


EVIDENCE_QUERIES = {
    "predict_port_dwell":
        "port dwell predictive validation interval limitations",

    "estimate_dwell_uncertainty":
        "empirical dwell uncertainty historical evidence limitations",

    "simulate_disruption":
        "stochastic simulation recovery assumptions geopolitical limitations",

    "optimize_recovery_policy":
        "economic optimization CVaR budget hypothetical savings human approval",
}


def validate_request(state):

    name = state.get("tool_name")

    if name not in TOOL_REGISTRY:

        return {
            "error": "Unsupported analytical tool",
            "status": "error",
            "trace": ["validate_request"],
        }

    arguments = state.get("arguments", {})

    if not isinstance(arguments, dict):

        return {
            "error": "Invalid tool arguments",
            "status": "error",
            "trace": ["validate_request"],
        }

    return {
        "error": None,
        "status": "validated",
        "trace": ["validate_request"],
    }


def execute_tool(state):

    trace = state["trace"] + [
        "execute_tool"
    ]

    try:

        result = TOOL_REGISTRY[
            state["tool_name"]
        ].invoke(
            state.get("arguments", {})
        )

        return {
            "analytical_result": result,
            "status": "executed",
            "trace": trace,
        }

    except (ValueError, TypeError) as exc:

        return {
            "error": str(exc),
            "status": "error",
            "trace": trace,
        }

    except Exception:

        return {
            "error": "Analytical execution failed",
            "status": "error",
            "trace": trace,
        }


def retrieve_evidence(state):

    query = EVIDENCE_QUERIES[
        state["tool_name"]
    ]

    try:

        result = retrieve_research_evidence.invoke({
            "query": query,
            "top_k": 4,
        })

        return {
            "evidence": result["evidence"],
            "trace": state["trace"] + [
                "retrieve_evidence"
            ],
        }

    except Exception:

        return {
            "error": "Research evidence retrieval failed",
            "status": "error",
            "trace": state["trace"] + [
                "retrieve_evidence"
            ],
        }


def assemble_response(state):

    trace = state["trace"] + [
        "assemble_response"
    ]

    if state.get("error"):

        return {
            "status": "error",
            "response": {
                "status": "error",
                "message": state["error"],
                "trace": trace,
            },
            "trace": trace,
        }

    result = state["analytical_result"]

    decision_status = result.get(
        "decision", {}
    ).get("status", "completed")

    evidence = state.get("evidence", [])

    return {
        "status": "completed",
        "response": {
            "status": decision_status,
            "tool": state["tool_name"],
            "result": result,
            "evidence": evidence,
            "grounding_status": (
                "evidence_retrieved"
                if evidence
                else "no_matching_evidence"
            ),
            "requires_human_approval": True,
            "autonomous_execution": False,
            "trace": trace,
        },
        "trace": trace,
    }


def route_after_validation(state):

    if state.get("error"):
        return "assemble_response"

    return "execute_tool"


def route_after_execution(state):

    if state.get("error"):
        return "assemble_response"

    return "retrieve_evidence"


def build_workflow():

    graph = StateGraph(AgentState)

    graph.add_node(
        "validate_request",
        validate_request,
    )

    graph.add_node(
        "execute_tool",
        execute_tool,
    )

    graph.add_node(
        "retrieve_evidence",
        retrieve_evidence,
    )

    graph.add_node(
        "assemble_response",
        assemble_response,
    )

    graph.add_edge(
        START,
        "validate_request",
    )

    graph.add_conditional_edges(
        "validate_request",
        route_after_validation,
        {
            "execute_tool": "execute_tool",
            "assemble_response": "assemble_response",
        },
    )

    graph.add_conditional_edges(
        "execute_tool",
        route_after_execution,
        {
            "retrieve_evidence": "retrieve_evidence",
            "assemble_response": "assemble_response",
        },
    )

    graph.add_edge(
        "retrieve_evidence",
        "assemble_response",
    )

    graph.add_edge(
        "assemble_response",
        END,
    )

    return graph.compile()


workflow = build_workflow()


def run_workflow(tool_name, arguments, question=""):

    state = workflow.invoke({
        "question": question,
        "tool_name": tool_name,
        "arguments": arguments,
    })

    return state["response"]
