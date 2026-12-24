import os
import time

from src.maritime_agent.access import (
    verify_access_code,
    check_request,
    MAX_REQUESTS,
)

import pandas as pd
import plotly.express as px
import streamlit as st

from src.maritime_agent.workflow import run_workflow
from src.maritime_agent.assistant import ask_manager_assistant
from src.maritime_agent.brief import generate_brief
from src.maritime_agent.provider import create_llm
from src.maritime_agent.diagnostics import diagnose_constraints


POLICY_NAMES = {
    "R76-00-NONE": "P0 - No recovery",
    "R76-01-FIXED-6H": "P1 - Fixed 6 hours",
    "R76-02-FIXED-12H": "P2 - Fixed 12 hours",
    "R76-03-PROP-25-CAP6": "P3 - Proportional 25%",
    "R76-04-PROP-50-CAP12": "P4 - Proportional 50%",
}


def money(value):
    return f"${float(value):,.2f}"


def render_result(response, key_prefix):

    status = response.get("status")

    if status == "clarification":
        st.warning(response.get("message"))
        return

    if status in {"error", "unsupported"}:
        st.warning(
            response.get("message", "Request unsuccessful.")
        )
        return

    result = response.get("result", {})
    decision = result.get("decision")

    if decision:

        if decision["status"] == "optimal":

            policy = decision["recommended_policy"]

            st.success(
                "Recommended feasible policy: "
                + POLICY_NAMES.get(policy, policy)
            )

            a, b, c, d = st.columns(4)

            a.metric(
                "Expected modeled cost",
                money(decision["expected_cost"]),
            )

            b.metric(
                "Expected modeled benefit",
                money(decision["expected_net_benefit"]),
            )

            c.metric(
                "Expected residual delay",
                f"{decision['expected_delay_hours']:.2f} h",
            )

            d.metric(
                "CVaR95 mean delay",
                f"{decision['cvar95_delay_hours']:.2f} h",
            )

            st.caption(
                "Recovery expenditure: "
                + money(decision["recovery_cost"])
            )

        elif decision["status"] == "infeasible":

            st.warning(
                "No policy satisfies both the budget "
                "and tail-risk constraints."
            )

            diagnostics = response.get("diagnostics")

            if diagnostics is None:
                diagnostics = diagnose_constraints(result)

            response["diagnostics"] = diagnostics

            alternatives = diagnostics.get(
                "alternatives", []
            )

            if alternatives:

                st.subheader("Constraint relaxation analysis")

                st.dataframe(
                    pd.DataFrame(alternatives),
                    hide_index=True,
                    use_container_width=True,
                )

            st.caption(
                "No management constraints have been changed."
            )

        comparison = pd.DataFrame(
            result.get("policy_comparison", [])
        )

        if not comparison.empty:

            comparison["Policy_Name"] = (
                comparison["Policy"]
                .map(POLICY_NAMES)
                .fillna(comparison["Policy"])
            )

            st.subheader("Economic policy comparison")

            chart = px.bar(
                comparison,
                x="Policy_Name",
                y="Risk_Adjusted_Cost",
                color="Feasible",
                labels={
                    "Policy_Name": "Recovery policy",
                    "Risk_Adjusted_Cost": (
                        "Risk-adjusted modeled cost (USD)"
                    ),
                },
            )

            st.plotly_chart(
                chart,
                use_container_width=True,
            )

            st.subheader("Risk and feasibility")

            columns = [
                "Policy_Name",
                "Expected_Mean_Delay_Hours",
                "CVaR95_Mean_Delay_Hours",
                "Recovery_Cost",
                "Expected_Total_Cost",
                "Expected_Net_Benefit",
                "Budget_Feasible",
                "Risk_Feasible",
                "Feasible",
            ]

            available = [
                col for col in columns
                if col in comparison.columns
            ]

            st.dataframe(
                comparison[available],
                hide_index=True,
                use_container_width=True,
            )

            st.download_button(
                "Download policy comparison CSV",
                data=comparison.to_csv(index=False),
                file_name="maritime_policy_comparison.csv",
                mime="text/csv",
                key=f"{key_prefix}_csv",
            )

    else:

        st.subheader("Analytical result")
        st.json(result)

    evidence = response.get("evidence", [])

    with st.expander("Research evidence and sources"):

        if not evidence:
            st.caption("No matching evidence retrieved.")

        for item in evidence:

            st.markdown(
                f"**{item.get('source', 'Research source')}**"
            )

            st.caption(
                str(item.get("chunk_id", ""))
            )

            st.write(item.get("text", ""))

    with st.expander("Analytical execution trace"):
        st.write(response.get("trace", []))

    brief = generate_brief(response)

    st.subheader("Management decision brief")
    st.markdown(brief)

    st.download_button(
        "Download management brief",
        data=brief,
        file_name="maritime_management_brief.md",
        mime="text/markdown",
        key=f"{key_prefix}_brief",
    )


def render_structured_workspace():

    st.subheader("Configure a disruption scenario")

    with st.form("maritime_decision_form"):

        a, b = st.columns(2)

        exposure = a.slider(
            "Affected eligible transitions (%)",
            0, 100, 25,
        )

        shock = b.number_input(
            "Central disruption magnitude (hours)",
            min_value=0.0,
            max_value=168.0,
            value=24.0,
        )

        st.subheader("Financial and risk requirements")

        a, b = st.columns(2)

        delay_cost = a.number_input(
            "Delay cost per hour (USD)",
            min_value=0.0,
            max_value=100000.0,
            value=500.0,
        )

        budget = b.number_input(
            "Recovery budget (USD)",
            min_value=0.0,
            max_value=1000000.0,
            value=10000.0,
        )

        risk_limit = a.number_input(
            "Maximum CVaR95 delay (hours)",
            min_value=0.0,
            max_value=10000.0,
            value=35.0,
        )

        risk_aversion = b.slider(
            "Tail-risk weighting",
            0.0, 1.0, 0.0, 0.05,
        )

        with st.expander("Advanced simulation assumptions"):

            spread = st.slider(
                "Disruption severity spread",
                0.0, 1.0, 0.5, 0.05,
            )

            recovery_min, recovery_max = st.slider(
                "Recovery effectiveness range",
                0.0, 1.0, (0.5, 1.0), 0.05,
            )

            correlation = st.slider(
                "Within-vessel exposure correlation",
                0.0, 1.0, 0.0, 0.05,
            )

            shared = st.checkbox(
                "Shared disruption severity",
                value=True,
            )

        st.caption(
            "Financial assumptions are hypothetical USD "
            "per assessed port-call outcome."
        )

        submitted = st.form_submit_button(
            "Evaluate recovery policies",
            type="primary",
        )

    if submitted:

        st.session_state.pop(
            "maritime_structured_result", None
        )

        arguments = {
            "exposure": exposure / 100,
            "shock_hours": shock,
            "delay_cost_per_hour": delay_cost,
            "recovery_budget": budget,
            "maximum_cvar_delay": risk_limit,
            "risk_aversion": risk_aversion,
            "severity_spread": spread,
            "recovery_min": recovery_min,
            "recovery_max": recovery_max,
            "vessel_correlation": correlation,
            "shared_severity": shared,
        }

        try:

            with st.spinner(
                "Simulating disruption and evaluating policies..."
            ):

                response = run_workflow(
                    "optimize_recovery_policy",
                    arguments,
                    question=(
                        "Evaluate economic recovery policies "
                        "under the specified constraints."
                    ),
                )

            st.session_state[
                "maritime_structured_result"
            ] = response

        except Exception:

            st.error(
                "Analysis failed. Review the inputs "
                "and local application logs."
            )

    if "maritime_structured_result" in st.session_state:

        st.caption(
            "Results correspond to the last submitted scenario."
        )

        render_result(
            st.session_state["maritime_structured_result"],
            "structured",
        )


def render_ai_workspace():

    st.subheader("Ask the maritime AI assistant")

    expected_code = os.getenv("MARITIME_DEMO_ACCESS_CODE")

    if not expected_code:
        st.info(
            "Live AI demonstration access is not configured. "
            "The structured workspace remains available."
        )
        return

    provided_code = st.text_input(
        "AI demonstration access code",
        type="password",
        key="maritime_demo_access_input",
    )

    if not verify_access_code(provided_code, expected_code):
        st.session_state.pop("maritime_ai_result", None)
        st.info(
            "Live AI access is restricted. "
            "Contact the researcher for a demonstration."
        )
        return

    request_count = st.session_state.get(
        "maritime_ai_request_count", 0
    )

    st.caption(
        f"AI requests remaining in this session: "
        f"{max(0, MAX_REQUESTS - request_count)}"
    )

    st.info(
        "Natural-language interpretation uses an external "
        "LLM. Submit only synthetic or approved information. "
        "Do not enter confidential research or personal data."
    )

    example = (
        "Recommend the most economical recovery policy "
        "for 25% disruption exposure and a 24-hour shock. "
        "Delay cost is $500 per hour, recovery budget is "
        "$10000, maximum CVaR95 delay is 35 hours, "
        "and risk aversion is zero."
    )

    with st.form("maritime_ai_form"):

        question = st.text_area(
            "Describe your business problem",
            value=example,
            height=160,
            max_chars=4000,
        )

        consent = st.checkbox(
            "I confirm this question contains only "
            "synthetic or approved information."
        )

        submitted = st.form_submit_button(
            "Ask AI assistant",
            type="primary",
        )

    if submitted:

        st.session_state.pop(
            "maritime_ai_result", None
        )

        if not consent:

            st.warning(
                "Confirm the data-sharing requirement first."
            )

        elif not question.strip():

            st.warning("Enter a maritime business question.")

        else:

            now = time.monotonic()

            allowed, message = check_request(
                question,
                st.session_state.get(
                    "maritime_ai_request_count", 0
                ),
                st.session_state.get(
                    "maritime_ai_last_request"
                ),
                now,
            )

            if not allowed:
                st.warning(message)
                return

            st.session_state["maritime_ai_request_count"] = (
                st.session_state.get(
                    "maritime_ai_request_count", 0
                ) + 1
            )

            st.session_state["maritime_ai_last_request"] = now

            try:

                with st.spinner(
                    "Interpreting and evaluating your request..."
                ):

                    llm = create_llm()

                    response = ask_manager_assistant(
                        question,
                        llm,
                    )

                st.session_state[
                    "maritime_ai_result"
                ] = response

            except Exception:

                st.warning(
                    "The AI provider is unavailable or "
                    "the request failed. Use the structured "
                    "workspace for API-independent analysis."
                )

    if "maritime_ai_result" in st.session_state:

        render_result(
            st.session_state["maritime_ai_result"],
            "assistant",
        )


def render_decision_workspace():

    st.title("Maritime Decision Intelligence")

    st.markdown(
        "Evaluate maritime disruption risk, compare recovery "
        "strategies and identify economically feasible decisions."
    )

    st.caption(
        "Research prototype | Scenario-based analysis | "
        "Human approval required"
    )

    mode = st.radio(
        "Operating mode",
        [
            "Structured decision workspace",
            "AI management assistant",
        ],
        horizontal=True,
        key="maritime_operating_mode",
    )

    if mode == "Structured decision workspace":
        render_structured_workspace()
    else:
        render_ai_workspace()

    st.divider()

    st.warning(
        "Results are conditional research simulations, "
        "not calibrated geopolitical forecasts. "
        "Financial benefits are modeled, not realized. "
        "Operational feasibility and implementation "
        "require independent human approval."
    )
