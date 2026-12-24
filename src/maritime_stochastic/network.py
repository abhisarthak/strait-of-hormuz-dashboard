from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

SOURCE = (
    ROOT / "outputs/tables/"
    "76_call_level_recovery_results.csv"
)

OUT = ROOT / "outputs/stochastic"

FIRST = "FIRST_CALL"
INTERPORT = "DISTINCT_PORT_INTERPORT_TRANSITION"
SAME_PORT = "SAME_PORT_SEQUENCE_LINK"


def load_network():

    df = pd.read_csv(SOURCE)

    df = df.loc[
        (df["Scenario_ID"] == "S75-BASE")
        & (
            df["Recovery_Policy_ID"]
            == "R76-00-NONE"
        )
    ].copy()

    df = df.sort_values([
        "IMO_Normalised",
        "Vessel_Call_Sequence_Number",
    ]).reset_index(drop=True)

    assert len(df) == 604
    assert df["IMO_Normalised"].nunique() == 155
    assert df["Simulation_Record_ID"].is_unique

    expected = {
        FIRST: 155,
        INTERPORT: 271,
        SAME_PORT: 178,
    }

    assert (
        df["Transition_Type"]
        .value_counts()
        .to_dict()
        == expected
    )

    first = df["Transition_Type"].eq(FIRST)

    elapsed = df[
        "Observed_Inter_Call_Elapsed_Hours"
    ]

    assert elapsed[first].isna().all()
    assert elapsed[~first].notna().all()

    assert np.isfinite(
        elapsed[~first]
    ).all()

    assert (elapsed[~first] >= 0).all()

    df["Interval_Cap"] = elapsed.fillna(0.0)

    df["Eligible"] = df[
        "Transition_Type"
    ].eq(INTERPORT)

    for _, group in df.groupby(
        "IMO_Normalised", sort=False
    ):

        assert (
            group.iloc[0]["Transition_Type"]
            == FIRST
        )

        assert (
            group["Transition_Type"].eq(FIRST).sum()
            == 1
        )

        np.testing.assert_array_equal(
            group["Vessel_Call_Sequence_Number"],
            np.arange(1, len(group) + 1),
        )

        assert (
            group["Previous_Simulation_Record_ID"]
            .iloc[1:].tolist()
            ==
            group["Simulation_Record_ID"]
            .iloc[:-1].tolist()
        )

    return df


if __name__ == "__main__":

    df = load_network()

    print("===== STOCHASTIC NETWORK =====")
    print("Calls:", len(df))
    print("Vessels:", df["IMO_Normalised"].nunique())
    print("Ports:", df["UNLOCODE_Normalised"].nunique())
    print("Eligible transitions:", df["Eligible"].sum())

    print(df["Transition_Type"].value_counts())

    print("\nNETWORK VALIDATION PASSED")
