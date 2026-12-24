import numpy as np
import pytest

from src.adaptive_bounded_recovery import (
    POLICIES,
    recovery_step,
)

from src.maritime_stochastic.network import (
    load_network,
    FIRST,
)

from src.maritime_stochastic.engine import (
    Scenario,
    generate_inputs,
    propagate,
    simulate,
)

from src.maritime_stochastic.risk import (
    cvar,
    summarize,
)


@pytest.fixture(scope="module")
def network():
    return load_network()


def test_network_population(network):

    assert len(network) == 604
    assert network["Eligible"].sum() == 271


def test_seed_reproducibility(network):

    s = Scenario(replications=10)

    a = generate_inputs(network, s)
    b = generate_inputs(network, s)

    for x, y in zip(a, b):
        np.testing.assert_array_equal(x, y)


def test_zero_exposure(network):

    result = simulate(
        Scenario(exposure=0, replications=10),
        network,
    )

    for values in result["policies"].values():

        assert (values["mean_delay"] == 0).all()


def test_zero_shock(network):

    result = simulate(
        Scenario(shock_hours=0, replications=10),
        network,
    )

    for values in result["policies"].values():

        assert (values["mean_delay"] == 0).all()


def test_full_exposure(network):

    _, _, affected = generate_inputs(
        network,
        Scenario(exposure=1, replications=10),
    )

    assert (affected.sum(axis=1) == 271).all()


def test_ineligible_transitions(network):

    shocks, _, _ = generate_inputs(
        network,
        Scenario(replications=10),
    )

    assert (
        shocks[:, ~network["Eligible"].to_numpy()]
        == 0
    ).all()


def test_no_effective_recovery(network):

    result = simulate(
        Scenario(
            recovery_min=0,
            recovery_max=0,
            replications=10,
        ),
        network,
    )

    baseline = result["policies"][
        "R76-00-NONE"
    ]["mean_delay"]

    for values in result["policies"].values():

        np.testing.assert_allclose(
            values["mean_delay"],
            baseline,
        )


def test_policy_dominance(network):

    result = simulate(
        Scenario(replications=30),
        network,
    )["policies"]

    def delay(policy):
        return result[policy]["mean_delay"]

    baseline = delay("R76-00-NONE")

    for values in result.values():

        assert (
            values["mean_delay"] <= baseline + 1e-9
        ).all()

    assert (
        delay("R76-02-FIXED-12H")
        <= delay("R76-01-FIXED-6H") + 1e-9
    ).all()

    assert (
        delay("R76-04-PROP-50-CAP12")
        <= delay("R76-03-PROP-25-CAP6") + 1e-9
    ).all()


@pytest.mark.parametrize(
    "policy_id",
    list(POLICIES),
)
def test_deterministic_equivalence(
    network,
    policy_id,
):

    shocks, eta, _ = generate_inputs(
        network,
        Scenario(
            replications=3,
            recovery_min=1,
            recovery_max=1,
        ),
    )

    policy = POLICIES[policy_id]

    actual, recovered = propagate(
        network, shocks, eta, policy
    )

    expected = np.zeros_like(actual)
    expected_recovered = np.zeros(3)

    for r in range(3):

        previous = 0.0

        for i, row in network.iterrows():

            first = row["Transition_Type"] == FIRST

            if first:
                previous = 0.0

            result = recovery_step(
                previous_delay=previous,
                shock=shocks[r, i],
                policy=policy,
                interval_cap=row["Interval_Cap"],
                first_call=first,
            )

            expected[r, i] = result.residual
            expected_recovered[r] += result.recovered

            previous = result.residual

    np.testing.assert_allclose(
        actual, expected, atol=1e-10
    )

    np.testing.assert_allclose(
        recovered, expected_recovered, atol=1e-10
    )


def test_cvar_known_example():

    assert np.isclose(
        cvar(np.arange(1, 101), 0.95),
        98.0,
    )


def test_cvar_constant():

    assert np.isclose(
        cvar(np.ones(100) * 10),
        10.0,
    )


def test_cvar_fractional_tail():

    assert np.isclose(
        cvar([1, 2, 3, 4], 0.625),
        11 / 3,
    )


def test_summary(network):

    result = summarize(
        simulate(
            Scenario(replications=100),
            network,
        )
    )

    assert len(result) == 5

    assert (
        result["CVaR95_Mean_Delay_Hours"]
        >= result["P95_Mean_Delay_Hours"] - 1e-9
    ).all()

    assert (
        result["MC_Standard_Error_Hours"] >= 0
    ).all()


@pytest.mark.parametrize("kwargs", [
    {"exposure": -0.1},
    {"exposure": 1.1},
    {"shock_hours": -1},
    {"severity_spread": 1.5},
    {"recovery_min": 0.9, "recovery_max": 0.5},
    {"replications": 0},
    {"vessel_correlation": 1.5},
    {"shock_hours": float("nan")},
])
def test_invalid_scenarios(kwargs):

    with pytest.raises(ValueError):
        Scenario(**kwargs)
