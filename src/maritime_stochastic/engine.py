from dataclasses import dataclass

import numpy as np

from src.adaptive_bounded_recovery import POLICIES

from src.maritime_stochastic.network import (
    FIRST,
    load_network,
)


@dataclass(frozen=True)
class Scenario:

    exposure: float = 0.25
    shock_hours: float = 24.0
    severity_spread: float = 0.50
    recovery_min: float = 0.50
    recovery_max: float = 1.00
    replications: int = 5000
    seed: int = 20261224
    shared_severity: bool = True
    vessel_correlation: float = 0.0

    def __post_init__(self):

        values = [
            self.exposure,
            self.shock_hours,
            self.severity_spread,
            self.recovery_min,
            self.recovery_max,
            self.vessel_correlation,
        ]

        if not np.isfinite(values).all():
            raise ValueError("Non-finite parameters")

        if not 0 <= self.exposure <= 1:
            raise ValueError("Invalid exposure")

        if self.shock_hours < 0:
            raise ValueError("Negative shock")

        if not 0 <= self.severity_spread <= 1:
            raise ValueError("Invalid severity spread")

        if not (
            0 <= self.recovery_min
            <= self.recovery_max <= 1
        ):
            raise ValueError("Invalid recovery range")

        if not 0 <= self.vessel_correlation <= 1:
            raise ValueError("Invalid vessel correlation")

        if (
            not isinstance(self.replications, int)
            or isinstance(self.replications, bool)
            or not 1 <= self.replications <= 20000
        ):
            raise ValueError("Invalid replication count")

        if (
            not isinstance(self.seed, int)
            or self.seed < 0
        ):
            raise ValueError("Invalid random seed")


def generate_inputs(network, scenario):

    rng = np.random.default_rng(scenario.seed)

    r = scenario.replications
    n = len(network)

    vessel_codes, vessels = np.unique(
        network["IMO_Normalised"].to_numpy(),
        return_inverse=True,
    )

    independent = rng.random((r, n))

    shared = rng.random(
        (r, len(vessel_codes))
    )[:, vessels]

    use_shared = rng.random((r, n)) < np.sqrt(
        scenario.vessel_correlation
    )

    exposure_draw = np.where(
        use_shared,
        shared,
        independent,
    )

    affected = (
        (exposure_draw < scenario.exposure)
        & network["Eligible"].to_numpy()[None, :]
    )

    severity_shape = (
        (r, 1)
        if scenario.shared_severity
        else (r, n)
    )

    if (
        scenario.shock_hours == 0
        or scenario.severity_spread == 0
    ):

        severity = np.full(
            severity_shape,
            scenario.shock_hours,
        )

    else:

        center = scenario.shock_hours
        spread = scenario.severity_spread

        severity = rng.triangular(
            center * (1 - spread),
            center,
            center * (1 + spread),
            size=severity_shape,
        )

    shocks = affected * severity

    effectiveness = rng.uniform(
        scenario.recovery_min,
        scenario.recovery_max,
        size=(r, 1),
    )

    return shocks, effectiveness, affected


def propagate(
    network,
    shocks,
    effectiveness,
    policy,
):

    shocks = np.asarray(shocks, dtype=float)
    effectiveness = np.asarray(
        effectiveness, dtype=float
    )

    if shocks.ndim != 2:
        raise ValueError("Invalid shock dimensions")

    r, n = shocks.shape

    if n != len(network) or r == 0:
        raise ValueError("Network shape mismatch")

    if effectiveness.shape != (r, 1):
        raise ValueError("Invalid effectiveness shape")

    if (
        not np.isfinite(shocks).all()
        or (shocks < 0).any()
    ):
        raise ValueError("Invalid shocks")

    if (
        not np.isfinite(effectiveness).all()
        or (effectiveness < 0).any()
        or (effectiveness > 1).any()
    ):
        raise ValueError("Invalid effectiveness")

    if policy.mode not in {"none", "fixed", "prop"}:
        raise ValueError("Unknown policy")

    if not (
        np.isfinite(policy.cap)
        and np.isfinite(policy.rate)
        and policy.cap >= 0
        and 0 <= policy.rate <= 1
    ):
        raise ValueError("Invalid recovery policy")

    residual = np.zeros((r, n))

    total_recovered = np.zeros(r)

    previous = np.zeros(r)

    first = network[
        "Transition_Type"
    ].eq(FIRST).to_numpy()

    caps = network["Interval_Cap"].to_numpy()

    if (
        not np.isfinite(caps).all()
        or (caps < 0).any()
    ):
        raise ValueError("Invalid interval caps")

    if (shocks[:, first] != 0).any():
        raise ValueError("First-call shocks prohibited")

    eta = effectiveness[:, 0]

    for i in range(n):

        if first[i]:
            previous = np.zeros(r)

        before = previous + shocks[:, i]

        if first[i] or policy.mode == "none":

            requested = np.zeros(r)

        elif policy.mode == "fixed":

            requested = np.minimum(
                policy.cap,
                before,
            )

        else:

            requested = np.minimum(
                policy.cap,
                policy.rate * before,
            )

        recovered = np.minimum(
            requested * eta,
            caps[i],
        )

        previous = np.maximum(
            0.0,
            before - recovered,
        )

        residual[:, i] = previous

        total_recovered += recovered

    return residual, total_recovered


def simulate(scenario, network=None):

    if network is None:
        network = load_network()

    shocks, effectiveness, affected = (
        generate_inputs(network, scenario)
    )

    results = {}

    # Identical random inputs for all policies.
    for policy_id, policy in POLICIES.items():

        residual, recovered = propagate(
            network,
            shocks,
            effectiveness,
            policy,
        )

        results[policy_id] = {
            "mean_delay": residual.mean(axis=1),
            "maximum_delay": residual.max(axis=1),
            "share_over_24h": (
                residual > 24
            ).mean(axis=1),
            "mean_recovered": (
                recovered / len(network)
            ),
        }

    return {
        "policies": results,
        "affected_counts": affected.sum(axis=1),
        "mean_effectiveness": float(
            effectiveness.mean()
        ),
        "network_calls": len(network),
        "eligible_transitions": int(
            network["Eligible"].sum()
        ),
    }
