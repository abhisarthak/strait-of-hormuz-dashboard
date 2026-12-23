# Independent Research Verification Report

## Audit date

24 December 2026

## Experimental scope

- 604 historical port calls
- 155 vessels
- 19 ports
- 16 designed disruption scenarios
- 5 recovery policies
- 80 scenario-policy combinations
- 48,320 call-level experimental records
- 12,400 vessel-level experimental records

## Independent numerical verification

The primary deterministic recovery recurrence was
independently reconstructed using the saved Script 76
experimental inputs.

Results:

- Replayed records: 48,320
- Maximum replay error: 0.0 hours
- Mismatched records: 0
- Mathematical validation checks: 13/13 passed

This verifies the recovery recurrence conditional on
the saved experimental inputs. It does not independently
validate upstream data preparation or disruption sampling.

## Three-model comparison

Mean simulated incremental departure delay in hours:

| Policy | Primary | Fixed-credit bounded | Adaptive bounded |
|---|---:|---:|---:|
| P0 | 36.841887 | 36.841887 | 36.841887 |
| P1 | 23.197227 | 23.349046 | 23.324067 |
| P2 | 15.112997 | 16.513330 | 16.087193 |
| P3 | 24.425965 | 24.548800 | 24.535203 |
| P4 | 16.107133 | 17.247529 | 16.986757 |

P2 reduction relative to the no-recovery baseline:

- Primary abstract recovery: 58.98%
- Fixed-credit bounded recovery: 55.18%
- Adaptive bounded recovery: 56.33%

## Methodological improvement

Script 77 restricts recovery credits inherited from
the primary unbounded trajectory.

This fixed-credit replay produced 207 call-level
instances and one scenario-level instance where
P2 performed worse than P1.

The adaptive bounded formulation recalculates
recovery demand using the current residual delay.

The adaptive experiment eliminated these
monotonicity reversals under the tested assumptions.

Historical scripts and outputs are preserved.

## Automated testing

The project includes mathematical unit tests,
experimental regression tests and dashboard
data-contract tests.

Run:

    python -m pytest tests -v

## Reproduction

Run:

    python scripts/verify_project.py

Generated evidence:

- outputs/audit/adaptive_policy_summary.csv
- outputs/audit/three_model_comparison.csv
- outputs/audit/validation_checks.csv

## Interpretation

The results are conditional deterministic simulation
outcomes, not measured operational improvements.

Observed elapsed time is not verified recoverable
schedule slack.

Policy dominance follows from the assumed recovery
rules and does not establish economic optimality.

Research approval and commercial data-distribution
permissions remain unverified.
