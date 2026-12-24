from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "simulation_inputs"

CUTOFF = pd.Timestamp(
    "2026-10-11 05:26:00",
    tz="UTC"
)

KEYS = [
    "IMO",
    "Port",
    "Arrival",
    "Departure",
]

CATEGORICAL_FEATURES = [
    "Port",
    "Service",
    "Flag",
]

NUMERICAL_FEATURES = [
    "Arrival_Hour",
    "Arrival_Weekday",
    "Arrival_Month",
]

FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)

TARGET = "Dwell_Hours"


def load_source(filename, source):

    raw = pd.read_csv(DATA / filename)

    service = (
        "Carrier Service Code"
        if source == "schedule"
        else "carrierServiceCode"
    )

    flag = (
        "Flag"
        if source == "schedule"
        else "vesselFlag"
    )

    df = pd.DataFrame({
        "IMO": raw["IMO_Analysis"].astype(int),
        "Port": raw["LOCODE_Analysis"],
        "Service": raw[service],
        "Flag": raw[flag],
        "Arrival": pd.to_datetime(
            raw["Actual_Arrival_UTC"],
            utc=True,
            format="mixed",
            errors="raise",
        ),
        "Departure": pd.to_datetime(
            raw["Actual_Departure_UTC"],
            utc=True,
            format="mixed",
            errors="raise",
        ),
        "Source": source,
    })

    for col in CATEGORICAL_FEATURES:
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .str.upper()
        )

    if df[KEYS].isna().any().any():
        raise ValueError("Missing call identity")

    if df.duplicated(KEYS).any():
        raise ValueError("Duplicate source call")

    return df


def build_dataset():

    schedule = load_source(
        "13_schedule_actual_baseline_conservative.csv",
        "schedule",
    )

    individual = load_source(
        "13_individual_actual_baseline.csv",
        "individual",
    )

    df = pd.concat(
        [schedule, individual],
        ignore_index=True,
    )

    df = df.drop_duplicates(
        KEYS,
        keep="first",
    ).copy()

    df[TARGET] = (
        df["Departure"] - df["Arrival"]
    ).dt.total_seconds() / 3600

    if not np.isfinite(df[TARGET]).all():
        raise ValueError("Non-finite dwell target")

    if (df[TARGET] <= 0).any():
        raise ValueError("Non-positive dwell target")

    df["Arrival_Hour"] = df["Arrival"].dt.hour
    df["Arrival_Weekday"] = df["Arrival"].dt.day_of_week
    df["Arrival_Month"] = df["Arrival"].dt.month

    df = df.sort_values(
        ["Arrival", "IMO", "Port"]
    ).reset_index(drop=True)

    return df


def temporal_split(df):

    train = df[
        df["Departure"] < CUTOFF
    ].copy()

    test = df[
        df["Arrival"] >= CUTOFF
    ].copy()

    excluded = df[
        (df["Arrival"] < CUTOFF)
        & (df["Departure"] >= CUTOFF)
    ].copy()

    if len(train) + len(test) + len(excluded) != len(df):
        raise ValueError("Split reconciliation failed")

    return train, test, excluded


if __name__ == "__main__":

    df = build_dataset()

    train, test, excluded = temporal_split(df)

    print("===== ML DATASET =====")
    print("Records:", len(df))
    print("Vessels:", df["IMO"].nunique())
    print("Ports:", df["Port"].nunique())

    print("\n===== FEATURES =====")
    print(FEATURES)

    print("\n===== TEMPORAL SPLIT =====")
    print("Cutoff:", CUTOFF)
    print("Development:", len(train))
    print("Test:", len(test))
    print("Excluded:", len(excluded))

    print("\n===== DEVELOPMENT TARGET =====")
    print(train[TARGET].describe())

    print("\n===== MISSING DEVELOPMENT FEATURES =====")
    print(train[FEATURES].isna().sum())

    print("\nDATASET PREPARATION COMPLETE")
