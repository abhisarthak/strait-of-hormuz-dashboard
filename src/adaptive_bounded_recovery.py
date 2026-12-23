"""Independent deterministic maritime recovery model."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class RecoveryPolicy:
    mode: str
    cap: float
    rate: float = 0.0


POLICIES = {
    "R76-00-NONE": RecoveryPolicy("none", 0),
    "R76-01-FIXED-6H": RecoveryPolicy("fixed", 6),
    "R76-02-FIXED-12H": RecoveryPolicy("fixed", 12),
    "R76-03-PROP-25-CAP6": RecoveryPolicy("prop", 6, 0.25),
    "R76-04-PROP-50-CAP12": RecoveryPolicy("prop", 12, 0.50),
}


@dataclass(frozen=True)
class RecoveryResult:
    before: float
    requested: float
    recovered: float
    residual: float


def recovery_step(
    previous_delay: float,
    shock: float,
    policy: RecoveryPolicy,
    interval_cap: float | None = None,
    first_call: bool = False,
) -> RecoveryResult:
    """Calculate one state-dependent recovery transition.

    interval_cap=None represents abstract unbounded recovery.
    A finite interval is a mathematical sensitivity bound,
    not verified operational schedule slack.
    """

    for value in (previous_delay, shock, policy.cap, policy.rate):
        if not math.isfinite(value) or value < 0:
            raise ValueError("Inputs must be finite and nonnegative")

    if policy.mode not in {"none", "fixed", "prop"}:
        raise ValueError("Unknown recovery policy")

    if policy.rate > 1:
        raise ValueError("Recovery rate must not exceed one")

    if interval_cap is not None:
        if not math.isfinite(interval_cap) or interval_cap < 0:
            raise ValueError("Invalid elapsed-time cap")

    before = previous_delay + shock

    if first_call or policy.mode == "none":
        requested = 0.0
    elif policy.mode == "fixed":
        requested = min(policy.cap, before)
    else:
        requested = min(
            policy.cap,
            policy.rate * before,
            before,
        )

    recovered = requested

    if interval_cap is not None:
        recovered = min(requested, interval_cap)

    residual = max(0.0, before - recovered)

    return RecoveryResult(
        before=before,
        requested=requested,
        recovered=recovered,
        residual=residual,
    )
