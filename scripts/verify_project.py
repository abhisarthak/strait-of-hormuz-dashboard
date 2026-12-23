"""Replay and verify the final maritime recovery experiments."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaptive_bounded_recovery import POLICIES, recovery_step

TABLES = ROOT / "outputs" / "tables"
AUDIT = ROOT / "outputs" / "audit"

P0, P1, P2, P3, P4 = POLICIES
TOL = 1e-6

KEYS = [
    "Scenario_ID",
    "Recovery_Policy_ID",
    "Simulation_Record_ID",
]


def replay(source):
    records = []

    groups = source.groupby([
        "Scenario_ID",
        "Recovery_Policy_ID",
        "IMO_Normalised",
    ])

    for (scenario, policy_id, vessel), group in groups:
        policy = POLICIES[policy_id]
        previous_u = 0.0
        previous_b = 0.0

        group = group.sort_values(
            "Vessel_Call_Sequence_Number"
        )

        for row in group.itertuples(index=False):
            shock = float(
                row.Transit_Elapsed_Time_Shock_Hours
            )

            first = row.Transition_Type == "FIRST_CALL"

            raw = row.Observed_Inter_Call_Elapsed_Hours

            interval = (
                0.0 if first or pd.isna(raw)
                else max(0.0, float(raw))
            )

            u = recovery_step(
                previous_u,
                shock,
                policy,
                first_call=first,
            )

            b = recovery_step(
                previous_b,
                shock,
                policy,
                interval_cap=interval,
                first_call=first,
            )

            records.append({
                "Scenario_ID": scenario,
                "Recovery_Policy_ID": policy_id,
                "Simulation_Record_ID":
                    row.Simulation_Record_ID,
                "IMO_Normalised": vessel,
                "Shock": shock,
                "Interval_Cap": interval,
                "Unbounded_Delay": u.residual,
                "Original_Delay":
                    row.Simulated_Departure_Delay_Hours,
                "Adaptive_Before": b.before,
                "Adaptive_Requested": b.requested,
                "Adaptive_Recovery": b.recovered,
                "Adaptive_Delay": b.residual,
            })

            previous_u = u.residual
            previous_b = b.residual

    return pd.DataFrame(records)


def validate(result):
    pivot = result.pivot(
        index=["Scenario_ID", "Simulation_Record_ID"],
        columns="Recovery_Policy_ID",
        values="Adaptive_Delay",
    )

    error = (
        result["Unbounded_Delay"]
        - result["Original_Delay"]
    ).abs()

    baseline = result[
        result["Recovery_Policy_ID"] == P0
    ]

    checks = {
        "Unbounded recurrence reproduced":
            error.le(TOL).all(),

        "Expected record count":
            len(result) == 48320,

        "Unique experimental keys":
            not result.duplicated(KEYS).any(),

        "No negative delays":
            result["Adaptive_Delay"].ge(-TOL).all(),

        "No negative recovery":
            result["Adaptive_Recovery"].ge(-TOL).all(),

        "Recovery within available delay":
            (
                result["Adaptive_Recovery"]
                <= result["Adaptive_Before"] + TOL
            ).all(),

        "Recovery within elapsed-time cap":
            (
                result["Adaptive_Recovery"]
                <= result["Interval_Cap"] + TOL
            ).all(),

        "Bounded delay not below unbounded delay":
            (
                result["Adaptive_Delay"]
                >= result["Unbounded_Delay"] - TOL
            ).all(),

        "P2 dominates or ties P1":
            (pivot[P2] <= pivot[P1] + TOL).all(),

        "P1 dominates or ties P3":
            (pivot[P1] <= pivot[P3] + TOL).all(),

        "P2 dominates or ties P4":
            (pivot[P2] <= pivot[P4] + TOL).all(),

        "P4 dominates or ties P3":
            (pivot[P4] <= pivot[P3] + TOL).all(),

        "P0 unchanged":
            np.allclose(
                baseline["Adaptive_Delay"],
                baseline["Original_Delay"],
                atol=TOL,
                rtol=0,
            ),
    }

    return checks, float(error.max())


def main():
    source = pd.read_csv(
        TABLES / "76_call_level_recovery_results.csv"
    )

    source = source[
        source["Scenario_ID"] != "S75-BASE"
    ].copy()

    if len(source) != 48320:
        raise ValueError("Unexpected source record count")

    if source.duplicated(KEYS).any():
        raise ValueError("Duplicate experimental keys")

    result = replay(source)

    checks, max_error = validate(result)

    validation = pd.DataFrame([
        {"Check": name, "Passed": bool(passed)}
        for name, passed in checks.items()
    ])

    print(validation.to_string(index=False))
    print("Maximum replay error:", max_error)

    if not all(checks.values()):
        raise RuntimeError("Independent validation failed")

    summary = result.groupby(
        "Recovery_Policy_ID"
    )["Adaptive_Delay"].agg(
        ["count", "mean", "sum", "max"]
    )

    summary["Reduction_Percent"] = (
        1 - summary["mean"] / summary.loc[P0, "mean"]
    ) * 100

    old = pd.read_csv(
        TABLES / "77_call_level_bounded_recovery_results.csv"
    )

    old = old[old["Scenario_ID"] != "S75-BASE"]

    comparison = pd.DataFrame({
        "Primary_Unbounded":
            result.groupby("Recovery_Policy_ID")[
                "Unbounded_Delay"
            ].mean(),

        "Original_Bounded":
            old.groupby("Recovery_Policy_ID")[
                "Script77_Departure_Delay_Hours"
            ].mean(),

        "Adaptive_Bounded":
            summary["mean"],
    })

    AUDIT.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        AUDIT / "adaptive_policy_summary.csv"
    )

    comparison.to_csv(
        AUDIT / "three_model_comparison.csv"
    )

    validation.to_csv(
        AUDIT / "validation_checks.csv",
        index=False,
    )

    print("\n===== ADAPTIVE RESULTS =====")
    print(summary.to_string())

    print("\n===== THREE-MODEL COMPARISON =====")
    print(comparison.to_string())

    print("\nChecks passed:", sum(checks.values()),
          "/", len(checks))

    print("Audit outputs:", AUDIT)


if __name__ == "__main__":
    main()
