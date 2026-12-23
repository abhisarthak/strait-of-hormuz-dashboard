import pytest

from src.adaptive_bounded_recovery import (
    POLICIES,
    RecoveryPolicy,
    recovery_step,
)

P0, P1, P2, P3, P4 = POLICIES


def test_no_recovery():
    r = recovery_step(10, 12, POLICIES[P0])
    assert r.residual == 22
    assert r.recovered == 0


def test_fixed_six_hours():
    r = recovery_step(10, 12, POLICIES[P1])
    assert r.recovered == 6
    assert r.residual == 16


def test_fixed_twelve_hours():
    r = recovery_step(10, 12, POLICIES[P2])
    assert r.recovered == 12
    assert r.residual == 10


def test_recovery_cannot_exceed_delay():
    r = recovery_step(0, 4, POLICIES[P2])
    assert r.recovered == 4
    assert r.residual == 0


def test_proportional_25_percent():
    r = recovery_step(0, 16, POLICIES[P3])
    assert r.recovered == 4
    assert r.residual == 12


def test_proportional_50_percent():
    r = recovery_step(0, 16, POLICIES[P4])
    assert r.recovered == 8
    assert r.residual == 8


def test_proportional_policy_cap():
    r = recovery_step(0, 100, POLICIES[P4])
    assert r.recovered == 12
    assert r.residual == 88


def test_elapsed_time_cap():
    r = recovery_step(
        0, 12, POLICIES[P2], interval_cap=4
    )
    assert r.recovered == 4
    assert r.residual == 8


def test_zero_elapsed_time():
    r = recovery_step(
        0, 12, POLICIES[P2], interval_cap=0
    )
    assert r.recovered == 0
    assert r.residual == 12


def test_first_call():
    r = recovery_step(
        0, 12, POLICIES[P2], first_call=True
    )
    assert r.recovered == 0


def test_adaptive_recalculates_remaining_delay():
    first = recovery_step(
        0, 12, POLICIES[P2], interval_cap=4
    )

    second = recovery_step(
        first.residual,
        0,
        POLICIES[P2],
        interval_cap=10,
    )

    assert first.residual == 8
    assert second.requested == 8
    assert second.recovered == 8
    assert second.residual == 0


@pytest.mark.parametrize(
    "delay,shock,interval",
    [
        (0, 12, 4),
        (10, 48, 8),
        (0, 0, 0),
        (100, 24, 50),
        (5, 6, 2),
    ],
)
def test_policy_monotonicity(delay, shock, interval):
    r1 = recovery_step(
        delay, shock, POLICIES[P1], interval
    )
    r2 = recovery_step(
        delay, shock, POLICIES[P2], interval
    )

    assert r2.residual <= r1.residual


@pytest.mark.parametrize(
    "delay,shock,interval",
    [
        (-1, 0, 5),
        (0, -1, 5),
        (0, 0, -1),
        (float("nan"), 0, 5),
        (0, float("inf"), 5),
    ],
)
def test_invalid_inputs(delay, shock, interval):
    with pytest.raises(ValueError):
        recovery_step(
            delay, shock, POLICIES[P2], interval
        )


def test_unknown_policy():
    with pytest.raises(ValueError):
        recovery_step(
            0, 12, RecoveryPolicy("invalid", 6)
        )
