from dataclasses import replace

import numpy as np
import pytest

from src.maritime_stochastic.network import load_network

from src.maritime_stochastic.engine import (
    Scenario,
    simulate,
    generate_inputs,
)


@pytest.fixture(scope="module")
def network():
    return load_network()


def test_exposure_monotonicity(network):

    base = Scenario(replications=100)

    low = simulate(
        replace(base, exposure=0.10),
        network,
    )

    high = simulate(
        replace(base, exposure=0.50),
        network,
    )

    for policy in low["policies"]:

        assert np.all(
            low["policies"][policy]["mean_delay"]
            <=
            high["policies"][policy]["mean_delay"]
            + 1e-9
        )


def test_severity_monotonicity(network):

    base = Scenario(replications=100)

    low = simulate(
        replace(base, shock_hours=6),
        network,
    )

    high = simulate(
        replace(base, shock_hours=48),
        network,
    )

    for policy in low["policies"]:

        assert np.all(
            low["policies"][policy]["mean_delay"]
            <=
            high["policies"][policy]["mean_delay"]
            + 1e-9
        )


def test_recovery_monotonicity(network):

    base = Scenario(replications=100)

    low = simulate(
        replace(
            base,
            recovery_min=0,
            recovery_max=0,
        ),
        network,
    )

    high = simulate(
        replace(
            base,
            recovery_min=1,
            recovery_max=1,
        ),
        network,
    )

    for policy in low["policies"]:

        assert np.all(
            high["policies"][policy]["mean_delay"]
            <=
            low["policies"][policy]["mean_delay"]
            + 1e-9
        )


def test_full_vessel_dependence(network):

    _, _, affected = generate_inputs(
        network,
        Scenario(
            replications=100,
            vessel_correlation=1,
        ),
    )

    for _, group in network.groupby(
        "IMO_Normalised"
    ):

        eligible = group.index[
            group["Eligible"]
        ].to_numpy()

        if len(eligible) > 1:

            block = affected[:, eligible]

            assert (
                block == block[:, :1]
            ).all()


def test_constant_severity(network):

    shocks, _, affected = generate_inputs(
        network,
        Scenario(
            replications=100,
            severity_spread=0,
            shock_hours=24,
        ),
    )

    assert (shocks[affected] == 24).all()


def test_recovery_effectiveness_bounds(network):

    _, effectiveness, _ = generate_inputs(
        network,
        Scenario(replications=100),
    )

    assert (effectiveness >= 0.5).all()
    assert (effectiveness <= 1.0).all()


def test_severity_bounds(network):

    shocks, _, affected = generate_inputs(
        network,
        Scenario(replications=100),
    )

    assert (shocks[affected] >= 12).all()
    assert (shocks[affected] <= 36).all()
