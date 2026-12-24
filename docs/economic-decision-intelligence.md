# Economic Decision Intelligence

## Objective

Select a maritime recovery policy by minimizing
risk-adjusted modeled cost subject to recovery
budget and CVaR delay constraints.

## Method

- Exact finite-policy enumeration
- Expected cost minimization
- CVaR-based risk adjustment
- Budget-constrained policy selection
- Break-even analysis
- Explicit infeasibility reporting
- Human approval requirement

## Reference financial assumptions

- Delay cost: USD 500 per hour
- Recovery budget: USD 10,000 per assessed call
- Maximum CVaR delay: 35 hours
- Risk weighting: 0

Recovery expenditure assumptions:

- P0: USD 0
- P1: USD 3,000
- P2: USD 7,000
- P3: USD 2,000
- P4: USD 5,000

## Reference results

- Optimal expected-cost policy: P3
- Expected modeled cost: USD 7,530.12
- Baseline modeled cost: USD 10,461.34
- Expected modeled net benefit: USD 2,931.22
- Relative expected cost reduction: 28.02%
- Expected residual delay: 11.0602 hours
- CVaR95 delay: 21.4716 hours

## Sensitivity experiments

- 625 decision configurations
- 3,125 individual policy evaluations
- 425 feasible configurations
- 200 infeasible configurations

Selection frequency:

- P4: 201
- P3: 134
- P0: 90
- Infeasible: 200

## Validation

132 project-wide automated tests passed.

## Limitations

All financial inputs are hypothetical.
Results are normalized per assessed port-call outcome.
Results do not represent realized company savings.
Policy frequencies are not real-world probabilities.
Operational feasibility requires independent assessment.
Recommendations require human approval.
Warehouse release optimization remains future research.

## Reproduction

python -m src.maritime_economics.experiment
python -m pytest tests -q
