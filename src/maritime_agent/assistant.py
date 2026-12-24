from src.maritime_agent.intent import (
    extract_intent,
)

from src.maritime_agent.workflow import (
    run_workflow,
)

from src.maritime_agent.retrieval import (
    retrieve_research_evidence,
)

from src.maritime_agent.diagnostics import (
    diagnose_constraints,
)


SCENARIO_FIELDS = {
    "exposure",
    "shock_hours",
    "severity_spread",
    "recovery_min",
    "recovery_max",
    "vessel_correlation",
    "shared_severity",
}

ECONOMIC_FIELDS = {
    "delay_cost_per_hour",
    "recovery_budget",
    "maximum_cvar_delay",
    "risk_aversion",
}

REQUIRED_FIELDS = {
    "predict_port_dwell": {"port"},
    "estimate_dwell_uncertainty": {"port"},
    "simulate_disruption": {
        "exposure",
        "shock_hours",
    },
    "optimize_recovery_policy": {
        "exposure",
        "shock_hours",
        "delay_cost_per_hour",
        "recovery_budget",
        "maximum_cvar_delay",
        "risk_aversion",
    },
}


def execute_intent(intent, question=""):

    action = intent.action

    if action in {
        "unsupported",
        "clarification",
    }:

        return {
            "status": action,
            "message": (
                intent.clarification
                or "Please provide a supported maritime question."
            ),
        }

    if action == "research_question":

        evidence = retrieve_research_evidence.invoke({
            "query": question,
            "top_k": 4,
        })

        return {
            "status": evidence["status"],
            "evidence": evidence["evidence"],
            "requires_human_approval": True,
        }

    values = intent.model_dump(
        exclude_none=True
    )

    missing = sorted(
        REQUIRED_FIELDS[action] - values.keys()
    )

    if missing:

        return {
            "status": "clarification",
            "missing_parameters": missing,
            "message": (
                "Please specify: "
                + ", ".join(missing)
            ),
        }

    if action in {
        "predict_port_dwell",
        "estimate_dwell_uncertainty",
    }:

        allowed = {"port"}

    elif action == "simulate_disruption":

        allowed = SCENARIO_FIELDS

    else:

        allowed = (
            SCENARIO_FIELDS | ECONOMIC_FIELDS
        )

    arguments = {
        key: value
        for key, value in values.items()
        if key in allowed
    }

    if "port" in arguments:

        arguments["port"] = (
            arguments["port"].strip().upper()
        )

        if not arguments["port"]:

            return {
                "status": "clarification",
                "message": "Please specify a port.",
            }

    response = run_workflow(
        action,
        arguments,
        question=question,
    )

    response["extracted_arguments"] = arguments

    if response["status"] == "infeasible":

        response["diagnostics"] = (
            diagnose_constraints(
                response["result"]
            )
        )

    return response


def ask_manager_assistant(question, llm):

    intent = extract_intent(
        question,
        llm,
    )

    return execute_intent(
        intent,
        question=question,
    )
