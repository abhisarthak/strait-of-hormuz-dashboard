"""Display independently verified recovery experiments."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


POLICY_LABELS = {
    "R76-00-NONE": "P0 - No recovery",
    "R76-01-FIXED-6H": "P1 - Fixed 6h",
    "R76-02-FIXED-12H": "P2 - Fixed 12h",
    "R76-03-PROP-25-CAP6": "P3 - Proportional 25%",
    "R76-04-PROP-50-CAP12": "P4 - Proportional 50%",
}


def render_research_audit():
    root = Path(__file__).resolve().parents[2]
    audit = root / "outputs" / "audit"

    required = [
        "adaptive_policy_summary.csv",
        "three_model_comparison.csv",
        "validation_checks.csv",
    ]

    missing = [
        name for name in required
        if not (audit / name).exists()
    ]

    st.header("Research Verification & Adaptive Sensitivity")

    if missing:
        st.warning(
            "Audit outputs unavailable. Run "
            "python scripts/verify_project.py "
            "from the project root."
        )
        return

    adaptive = pd.read_csv(audit / required[0])
    comparison = pd.read_csv(audit / required[1])
    checks = pd.read_csv(audit / required[2])

    p0 = comparison.loc[
        comparison["Recovery_Policy_ID"] == "R76-00-NONE"
    ].iloc[0]

    p2 = comparison.loc[
        comparison["Recovery_Policy_ID"] == "R76-02-FIXED-12H"
    ].iloc[0]

    primary_reduction = 100 * (
        1 - p2["Primary_Unbounded"]
        / p0["Primary_Unbounded"]
    )

    bounded_reduction = 100 * (
        1 - p2["Original_Bounded"]
        / p0["Original_Bounded"]
    )

    adaptive_reduction = 100 * (
        1 - p2["Adaptive_Bounded"]
        / p0["Adaptive_Bounded"]
    )

    passed = (
        checks["Passed"].astype(str)
        .str.lower().eq("true").sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Primary reduction",
        f"{primary_reduction:.2f}%"
    )

    c2.metric(
        "Fixed-credit bounded",
        f"{bounded_reduction:.2f}%"
    )

    c3.metric(
        "Adaptive bounded",
        f"{adaptive_reduction:.2f}%"
    )

    c4.metric(
        "Validation checks",
        f"{passed}/{len(checks)}"
    )

    st.caption(
        "All reductions are relative to the "
        "corresponding no-recovery baseline."
    )

    chart = comparison.copy()

    chart["Policy"] = chart[
        "Recovery_Policy_ID"
    ].map(POLICY_LABELS)

    long = chart.melt(
        id_vars=["Policy"],
        value_vars=[
            "Primary_Unbounded",
            "Original_Bounded",
            "Adaptive_Bounded",
        ],
        var_name="Model",
        value_name="Mean departure delay (hours)",
    )

    long["Model"] = long["Model"].map({
        "Primary_Unbounded": "Primary abstract",
        "Original_Bounded": "Fixed-credit bounded",
        "Adaptive_Bounded": "Adaptive bounded",
    })

    fig = px.bar(
        long,
        x="Policy",
        y="Mean departure delay (hours)",
        color="Model",
        barmode="group",
        title="Three-model recovery comparison",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Adaptive recovery results")

    display = adaptive.copy()

    display["Recovery_Policy_ID"] = display[
        "Recovery_Policy_ID"
    ].map(POLICY_LABELS)

    st.dataframe(
        display.round(4),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Independent mathematical validation"):
        st.dataframe(
            checks,
            use_container_width=True,
            hide_index=True,
        )

        st.write(
            f"Experimental records represented: "
            f"{int(adaptive['count'].sum()):,}"
        )

    with st.expander("Methodology and limitations"):
        st.markdown("""
- The primary model uses abstract recovery credits.
- The original bounded model caps precomputed credits.
- The adaptive model recalculates recovery demand
  using the current residual delay.
- Observed inter-call elapsed time is a mathematical
  bound, not verified operational schedule slack.
- Policy dominance follows from the assumed recovery
  rules; it is not evidence of economic optimality.
- Results represent deterministic hypothetical
  scenarios, not measured real-world improvements.
- Historical data preparation, disruption sampling,
  research approvals and distribution permissions
  require separate verification.
""")

    st.download_button(
        "Download three-model comparison",
        comparison.to_csv(index=False),
        file_name="three_model_comparison.csv",
        mime="text/csv",
        key="audit_comparison_download",
    )
