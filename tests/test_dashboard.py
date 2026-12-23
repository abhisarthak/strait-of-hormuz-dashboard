from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "outputs" / "audit"


def test_dashboard_source_compiles():
    files = [
        ROOT / "strait_of_hormuz_v2" / "app.py",
        ROOT / "strait_of_hormuz_v2" /
        "services" / "research_audit.py",
    ]

    for path in files:
        compile(path.read_text(), str(path), "exec")


def test_dashboard_audit_files_exist():
    for name in [
        "adaptive_policy_summary.csv",
        "three_model_comparison.csv",
        "validation_checks.csv",
    ]:
        assert (AUDIT / name).is_file()


def test_dashboard_comparison_schema():
    df = pd.read_csv(
        AUDIT / "three_model_comparison.csv"
    )

    assert len(df) == 5
    assert df["Recovery_Policy_ID"].is_unique

    for column in [
        "Primary_Unbounded",
        "Original_Bounded",
        "Adaptive_Bounded",
    ]:
        assert df[column].notna().all()
        assert df[column].ge(0).all()


def test_dashboard_headline_metrics():
    df = pd.read_csv(
        AUDIT / "three_model_comparison.csv"
    ).set_index("Recovery_Policy_ID")

    p0 = df.loc["R76-00-NONE"]
    p2 = df.loc["R76-02-FIXED-12H"]

    expected = {
        "Primary_Unbounded": 58.97876643073812,
        "Original_Bounded": 55.17784050481218,
        "Adaptive_Bounded": 56.33450361382617,
    }

    for column, value in expected.items():
        reduction = 100 * (
            1 - p2[column] / p0[column]
        )

        assert reduction == pytest.approx(value)


def test_dashboard_validation_status():
    df = pd.read_csv(
        AUDIT / "validation_checks.csv"
    )

    assert len(df) == 13

    assert (
        df["Passed"].astype(str)
        .str.lower().eq("true").all()
    )
