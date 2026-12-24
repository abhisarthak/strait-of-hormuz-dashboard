# Maritime Stochastic Intelligence

## Objective

Evaluate maritime schedule recovery policies under
uncertain disruption exposure, severity, recovery
effectiveness and within-vessel dependence.

## Historical network

- 604 historical port calls
- 155 vessels
- 19 ports
- 271 eligible inter-port transitions
- 178 same-port sequence links
- 155 first calls

## Methodology

- Vectorized NumPy Monte Carlo simulation
- Bernoulli transition exposure
- Triangular disruption severity
- Uniform recovery effectiveness
- Configurable within-vessel exposure dependence
- Shared or independent disruption severity
- Common random numbers across recovery policies
- Adaptive elapsed-time-bounded recovery recurrence

## Reference experiment

- 5,000 independent scenario replications
- Five recovery policies
- 25% marginal transition exposure
- Central shock magnitude: 24 hours
- Shock range: 12 to 36 hours
- Recovery effectiveness: 50% to 100%
- Seed: 20261224
- 15,100,000 simulated call-policy outcomes

## Reference results

| Policy | Expected delay | P95 | CVaR95 |
|---|---:|---:|---:|
| No recovery | 20.9227 | 30.0384 | 32.6025 |
| Fixed 6h | 10.2501 | 18.8555 | 21.2639 |
| Fixed 12h | 4.8581 | 10.9228 | 12.9511 |
| Proportional 25% | 11.0602 | 19.0933 | 21.4716 |
| Proportional 50% | 5.7015 | 11.4580 | 13.4400 |

All delay values are in hours.

P95 and CVaR refer to the distribution of the
replication-level mean residual departure delay.

## Sensitivity and convergence

- 190 policy configurations
- 540,882,000 simulated call-policy outcomes
- Six replication-count configurations
- Five independent random seeds
- Sixteen disruption exposure/severity combinations
- Four recovery effectiveness ranges
- Five within-vessel dependence configurations
- Two severity dependence configurations

The reference experiment and sensitivity experiments
together evaluate 555,982,000 computational outcomes,
including repeated configurations.

## Principal findings

- P2 reduces expected delay by 76.7809% in the
  reference stochastic scenario.
- Increasing within-vessel exposure correlation from
  zero to one increases P2 expected delay from
  4.8581 to 13.2233 hours.
- Corresponding CVaR95 increases from 12.9511
  to 40.5885 hours.
- P2 Monte Carlo standard error decreases from
  0.3537 hours at 100 replications to 0.0301 hours
  at 10,000 replications.

## Mathematical verification

- 80 deterministic scenario-policy combinations
- 48,320 call-level records replayed
- Maximum numerical error: 0.0
- Mismatched records: 0
- Maximum recovery total error: 0.0
- Project-wide automated tests: 89 passed

## Limitations

- Disruption probabilities and severity distributions
  are conditional experimental assumptions.
- Recovery effectiveness is not empirically calibrated.
- Observed elapsed time is not proven recoverable slack.
- Simulated outcomes are not independent historical data.
- Monte Carlo confidence intervals quantify numerical
  estimation precision, not external model validity.
- Stronger mathematical recovery policies are expected
  to produce lower residual delays.
- Operational feasibility and realized financial savings
  have not been established.
- Predictive dwell uncertainty is not yet integrated.
- Warehouse release optimization remains future work.

## Reproduction

python -m src.maritime_stochastic.network
python -m src.maritime_stochastic.experiment
python -m src.maritime_stochastic.sensitivity
python -m src.maritime_stochastic.replay
python -m pytest tests -q
