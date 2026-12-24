def generate_brief(response):

    status = response["status"]

    if status in {
        "error",
        "clarification",
        "unsupported",
    }:

        return response.get(
            "message",
            "Unable to complete the request."
        )

    lines = ["# Maritime Management Brief"]

    result = response.get("result", {})

    scenario = result.get("scenario", {})
    economics = result.get("economic_inputs", {})

    if not isinstance(scenario, dict):
        scenario = {}

    if not isinstance(economics, dict):
        economics = {}

    if scenario or economics:

        lines.extend([
            "",
            "## Scenario and management assumptions",
        ])

        scenario_fields = [
            ("exposure", "Affected eligible transitions"),
            ("shock_hours", "Central disruption magnitude"),
            ("severity_spread", "Disruption severity spread"),
            ("recovery_min", "Minimum recovery effectiveness"),
            ("recovery_max", "Maximum recovery effectiveness"),
            ("vessel_correlation", "Vessel exposure correlation"),
            ("shared_severity", "Shared disruption severity"),
            ("replications", "Monte Carlo replications"),
            ("seed", "Simulation seed"),
        ]

        for key, label in scenario_fields:

            if key not in scenario:
                continue

            value = scenario[key]

            if key == "exposure":
                value = f"{100 * float(value):.2f}%"

            elif key == "shock_hours":
                value = f"{float(value):.2f} hours"

            lines.append(f"- {label}: {value}")

        economic_fields = [
            (
                "delay_cost_per_hour",
                "Delay cost per hour",
                "money",
            ),
            (
                "recovery_budget",
                "Recovery budget",
                "money",
            ),
            (
                "maximum_cvar_delay",
                "Maximum CVaR95 delay",
                "hours",
            ),
            (
                "risk_aversion",
                "Tail-risk weighting",
                "number",
            ),
        ]

        for key, label, unit in economic_fields:

            if key not in economics:
                continue

            value = float(economics[key])

            if unit == "money":
                formatted = f"${value:,.2f}"

            elif unit == "hours":
                formatted = f"{value:.2f} hours"

            else:
                formatted = f"{value:.2f}"

            lines.append(f"- {label}: {formatted}")

        lines.extend([
            "",
            "Financial assumptions are hypothetical USD "
            "per assessed port-call outcome.",
        ])

    if status == "optimal":

        result = response["result"]
        decision = result["decision"]

        lines.extend([
            "",
            "## Recommended policy",
            decision["recommended_policy"],
            "",
            "## Financial and operational implications",
            (
                "Expected modeled cost: "
                f"${decision['expected_cost']:,.2f}"
            ),
            (
                "Expected modeled net benefit: "
                f"${decision['expected_net_benefit']:,.2f}"
            ),
            (
                "Expected residual delay: "
                f"{decision['expected_delay_hours']:.2f} hours"
            ),
            (
                "CVaR95 of network mean delay: "
                f"{decision['cvar95_delay_hours']:.2f} hours"
            ),
            (
                "Recovery expenditure: "
                f"${decision['recovery_cost']:,.2f}"
            ),
            "",
            "Financial values are hypothetical USD "
            "per assessed port-call outcome.",
        ])

    elif status == "infeasible":

        lines.extend([
            "",
            "## No feasible policy",
            "No available policy satisfies both "
            "the specified budget and tail-risk limits.",
            "",
            "## Constraint relaxation analysis",
        ])

        for item in response.get(
            "diagnostics", {}
        ).get("alternatives", []):

            lines.append(
                f"- {item['policy']}: "
                "additional budget required "
                f"${item['additional_budget_required']:,.2f}; "
                "additional risk tolerance "
                f"{item['additional_risk_tolerance_hours']:.2f} hours."
            )

        lines.append(
            "No constraints have been changed."
        )

    else:

        lines.extend([
            "",
            "## Analytical result",
            "See the accompanying structured results "
            "or retrieved research evidence.",
        ])

    lines.extend([
        "",
        "## Research evidence",
    ])

    evidence = response.get("evidence", [])

    if evidence:

        for item in evidence:

            lines.append(
                f"- {item['source']} "
                f"({item['chunk_id']})"
            )

    else:

        lines.append(
            "No matching research evidence retrieved."
        )

    lines.extend([
        "",
        "## Limitations and approval",
        "This is research-based decision support.",
        "It is not a calibrated geopolitical forecast.",
        "Modeled financial benefits are not realized savings.",
        "Operational feasibility requires independent review.",
        "Human approval is required before implementation.",
    ])

    return "\n".join(lines)
