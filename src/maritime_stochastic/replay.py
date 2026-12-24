import numpy as np
import pandas as pd

from src.adaptive_bounded_recovery import (
    POLICIES,
    recovery_step,
)

from src.maritime_stochastic.network import (
    SOURCE,
    OUT,
    FIRST,
    load_network,
)

from src.maritime_stochastic.engine import propagate


def main():

    network = load_network()

    source = pd.read_csv(SOURCE)

    source = source.loc[
        source["Scenario_ID"] != "S75-BASE"
    ].copy()

    assert len(source) == 48320

    ids = network["Simulation_Record_ID"]

    first = network[
        "Transition_Type"
    ].eq(FIRST).to_numpy()

    caps = network["Interval_Cap"].to_numpy()

    rows = []

    for scenario_id, scenario in source.groupby(
        "Scenario_ID"
    ):

        for policy_id, policy in POLICIES.items():

            group = scenario.loc[
                scenario["Recovery_Policy_ID"]
                == policy_id
            ]

            assert len(group) == len(network)

            assert group[
                "Simulation_Record_ID"
            ].is_unique

            group = group.set_index(
                "Simulation_Record_ID"
            ).loc[ids]

            shocks = group[
                "Transit_Elapsed_Time_Shock_Hours"
            ].to_numpy(dtype=float)

            assert (
                group[
                    "Port_Call_Duration_Shock_Hours"
                ] == 0
            ).all()

            actual, recovered = propagate(
                network,
                shocks.reshape(1, -1),
                np.ones((1, 1)),
                policy,
            )

            expected = np.zeros(len(network))

            previous = 0.0
            expected_recovery = 0.0

            for i in range(len(network)):

                if first[i]:
                    previous = 0.0

                result = recovery_step(
                    previous_delay=previous,
                    shock=shocks[i],
                    policy=policy,
                    interval_cap=caps[i],
                    first_call=bool(first[i]),
                )

                expected[i] = result.residual

                expected_recovery += (
                    result.recovered
                )

                previous = result.residual

            error = np.abs(
                actual[0] - expected
            )

            recovery_error = abs(
                recovered[0]
                - expected_recovery
            )

            rows.append({
                "Scenario": scenario_id,
                "Policy": policy_id,
                "Records": len(network),
                "Maximum_Error": error.max(),
                "Mismatches": int(
                    (error > 1e-10).sum()
                ),
                "Recovery_Total_Error":
                    recovery_error,
                "Mean_Adaptive_Delay":
                    actual.mean(),
            })

    audit = pd.DataFrame(rows)

    assert len(audit) == 80
    assert audit["Records"].sum() == 48320
    assert audit["Mismatches"].sum() == 0

    assert (
        audit["Recovery_Total_Error"]
        <= 1e-8
    ).all()

    OUT.mkdir(parents=True, exist_ok=True)

    audit.to_csv(
        OUT / "deterministic_replay.csv",
        index=False,
    )

    print("===== FULL DETERMINISTIC REPLAY =====")
    print("Scenario-policy combinations:", len(audit))
    print("Records replayed:", audit["Records"].sum())
    print("Maximum numerical error:",
          audit["Maximum_Error"].max())
    print("Mismatched records:",
          audit["Mismatches"].sum())
    print("Maximum recovery total error:",
          audit["Recovery_Total_Error"].max())

    print("\n===== ADAPTIVE POLICY MEANS =====")

    print(
        audit.groupby("Policy")[
            "Mean_Adaptive_Delay"
        ].mean().to_string()
    )

    print("\nFULL REPLAY VALIDATION PASSED")


if __name__ == "__main__":
    main()
