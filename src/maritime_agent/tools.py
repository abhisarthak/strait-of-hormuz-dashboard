from dataclasses import asdict
from functools import lru_cache
import json

import pandas as pd

from langchain_core.tools import tool

from src.maritime_ml.dataset import (
    build_dataset,
    temporal_split,
)

from src.maritime_ml.predictor import (
    PortDwellPredictor,
)

from src.maritime_ml.empirical import (
    EmpiricalDwellModel,
)

from src.maritime_stochastic.network import (
    load_network,
)

from src.maritime_stochastic.engine import (
    Scenario,
    simulate,
)

from src.maritime_stochastic.risk import (
    summarize,
)

from src.maritime_economics.decision import (
    EconomicInputs,
    DEFAULT_COSTS,
    select_policy,
)


def records(frame):

    return json.loads(
        frame.to_json(
            orient="records",
            double_precision=15,
        )
    )


@lru_cache(maxsize=1)
def development_data():

    train, _, _ = temporal_split(
        build_dataset()
    )

    return train


@lru_cache(maxsize=1)
def predictive_model():

    train = development_data()

    cutoff = train["Arrival"].quantile(0.75)

    proper = train.loc[
        train["Departure"] < cutoff
    ]

    calibration = train.loc[
        train["Arrival"] >= cutoff
    ]

    return (
        PortDwellPredictor()
        .fit(proper)
        .calibrate(calibration, alpha=0.1)
    )


@lru_cache(maxsize=1)
def empirical_model():

    return EmpiricalDwellModel(
        pooling_strength=10
    ).fit(development_data())


@lru_cache(maxsize=1)
def network_data():

    return load_network()


@tool
def predict_port_dwell(port: str) -> dict:
    """Predict port dwell time with a calibrated interval.
    Input port must be a UN/LOCODE string.
    """

    result = predictive_model().explain(port)

    return {
        **result,
        "target": "Historical port dwell duration",
        "unit": "hours",
        "limitations": [
            "Not a geopolitical disruption forecast",
            "Intervals do not guarantee future coverage",
            "Sparse ports have limited local evidence",
        ],
    }


@tool
def estimate_dwell_uncertainty(
    port: str,
    samples: int = 10000,
) -> dict:
    """Estimate empirical port dwell uncertainty,
    percentiles and threshold exceedance probabilities.
    """

    if not 100 <= samples <= 20000:
        raise ValueError(
            "Samples must be between 100 and 20000"
        )

    result = empirical_model().summarize(
        port,
        size=samples,
        seed=20261224,
    )

    return {
        **result,
        "limitations": [
            "Pooling strength 10 is assumed",
            "Distributional accuracy is not independently validated",
            "Do not add dwell directly to disruption delay",
        ],
    }


def run_simulation(
    exposure=0.25,
    shock_hours=24.0,
    severity_spread=0.5,
    recovery_min=0.5,
    recovery_max=1.0,
    vessel_correlation=0.0,
    shared_severity=True,
    replications=5000,
):

    if not 100 <= replications <= 10000:
        raise ValueError(
            "Replications must be between 100 and 10000"
        )

    if not 0 <= shock_hours <= 168:
        raise ValueError(
            "Shock must be between 0 and 168 hours"
        )

    scenario = Scenario(
        exposure=exposure,
        shock_hours=shock_hours,
        severity_spread=severity_spread,
        recovery_min=recovery_min,
        recovery_max=recovery_max,
        vessel_correlation=vessel_correlation,
        shared_severity=shared_severity,
        replications=replications,
        seed=20261224,
    )

    simulation = simulate(
        scenario,
        network=network_data(),
    )

    summary = summarize(simulation)

    return scenario, summary


@tool
def simulate_disruption(
    exposure: float = 0.25,
    shock_hours: float = 24.0,
    severity_spread: float = 0.5,
    recovery_min: float = 0.5,
    recovery_max: float = 1.0,
    vessel_correlation: float = 0.0,
    shared_severity: bool = True,
    replications: int = 5000,
) -> dict:
    """Run a conditional stochastic maritime stress test.
    Exposure is a fraction between zero and one.
    Shock duration is measured in hours.
    """

    scenario, summary = run_simulation(
        exposure=exposure,
        shock_hours=shock_hours,
        severity_spread=severity_spread,
        recovery_min=recovery_min,
        recovery_max=recovery_max,
        vessel_correlation=vessel_correlation,
        shared_severity=shared_severity,
        replications=replications,
    )

    return {
        "scenario": asdict(scenario),
        "policies": records(summary),
        "interpretation": (
            "Conditional stochastic stress test, "
            "not a calibrated geopolitical forecast"
        ),
    }


@tool
def optimize_recovery_policy(
    exposure: float = 0.25,
    shock_hours: float = 24.0,
    delay_cost_per_hour: float = 500.0,
    recovery_budget: float = 10000.0,
    maximum_cvar_delay: float = 35.0,
    risk_aversion: float = 0.0,
    severity_spread: float = 0.5,
    recovery_min: float = 0.5,
    recovery_max: float = 1.0,
    vessel_correlation: float = 0.0,
    shared_severity: bool = True,
    replications: int = 5000,
    recovery_costs: dict[str, float] | None = None,
) -> dict:
    """Run a custom disruption scenario and select the
    feasible recovery policy minimizing risk-adjusted cost.
    Financial inputs are hypothetical USD per assessed call.
    Risk aversion is a fraction between zero and one.
    """

    inputs = EconomicInputs(
        delay_cost_per_hour=delay_cost_per_hour,
        recovery_budget=recovery_budget,
        maximum_cvar_delay=maximum_cvar_delay,
        risk_aversion=risk_aversion,
    )

    scenario, summary = run_simulation(
        exposure=exposure,
        shock_hours=shock_hours,
        severity_spread=severity_spread,
        recovery_min=recovery_min,
        recovery_max=recovery_max,
        vessel_correlation=vessel_correlation,
        shared_severity=shared_severity,
        replications=replications,
    )

    costs = (
        DEFAULT_COSTS.copy()
        if recovery_costs is None
        else recovery_costs
    )

    decision, comparison = select_policy(
        summary,
        inputs,
        costs,
    )

    return {
        "scenario": asdict(scenario),
        "economic_inputs": asdict(inputs),
        "recovery_costs": costs,
        "decision": decision,
        "policy_comparison": records(comparison),
        "financial_assumptions": "Hypothetical",
        "requires_human_approval": True,
        "limitations": [
            "No realized savings are established",
            "Operational feasibility is not established",
            "Warehouse release optimization is not implemented",
        ],
    }


ANALYTICAL_TOOLS = [
    predict_port_dwell,
    estimate_dwell_uncertainty,
    simulate_disruption,
    optimize_recovery_policy,
]


TOOL_REGISTRY = {
    item.name: item
    for item in ANALYTICAL_TOOLS
}
