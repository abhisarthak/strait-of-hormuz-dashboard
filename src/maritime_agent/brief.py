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
