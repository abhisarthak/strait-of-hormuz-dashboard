import pandas as pd
import pytest

from scripts.verify_project import (
    TABLES,
    P0,
    P2,
    replay,
    validate,
)


@pytest.fixture(scope="module")
def experimental_results():
    source = pd.read_csv(
        TABLES / "76_call_level_recovery_results.csv"
    )

    source = source[
        source["Scenario_ID"] != "S75-BASE"
    ].copy()

    return replay(source)


def test_all_validation_checks(experimental_results):
    checks, max_error = validate(experimental_results)

    assert len(checks) == 13
    assert all(checks.values())
    assert max_error <= 1e-6


def test_experimental_dimensions(experimental_results):
    df = experimental_results

    assert len(df) == 48320
    assert df["Scenario_ID"].nunique() == 16
    assert df["Recovery_Policy_ID"].nunique() == 5

    sizes = df.groupby([
        "Scenario_ID", "Recovery_Policy_ID"
    ]).size()

    assert len(sizes) == 80
    assert sizes.eq(604).all()


def test_primary_headline(experimental_results):
    means = experimental_results.groupby(
        "Recovery_Policy_ID"
    )["Unbounded_Delay"].mean()

    reduction = 100 * (1 - means[P2] / means[P0])

    assert means[P0] == pytest.approx(
        36.841887417218544
    )

    assert means[P2] == pytest.approx(
        15.112996688741722
    )

    assert reduction == pytest.approx(
        58.97876643073812
    )


def test_adaptive_headline(experimental_results):
    means = experimental_results.groupby(
        "Recovery_Policy_ID"
    )["Adaptive_Delay"].mean()

    reduction = 100 * (1 - means[P2] / means[P0])

    assert means[P2] == pytest.approx(
        16.087193018763795
    )

    assert reduction == pytest.approx(
        56.33450361382617
    )
