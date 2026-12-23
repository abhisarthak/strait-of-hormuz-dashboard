# Mathematical Recovery Formulation

## State variables

For vessel v and represented call i:

- D(i-1): previous residual departure delay
- S(i): current disruption shock
- A(i): accumulated delay before recovery
- R(i): applied recovery credit
- D(i): residual departure delay
- C: policy recovery cap
- T(i): observed inter-call elapsed-time bound
- alpha: proportional recovery rate

## Delay accumulation

A(i) = D(i-1) + S(i)

## Primary abstract recovery

Fixed policy:

R(i) = min(C, A(i))

Proportional policy:

R(i) = min(alpha * A(i), C, A(i))

## Adaptive bounded recovery

Fixed policy:

R(i) = min(C, A(i), T(i))

Proportional policy:

R(i) = min(alpha * A(i), C, A(i), T(i))

## Residual delay

D(i) = max(0, A(i) - R(i))

Recovery is disabled at the first represented call
and under the no-recovery policy.

## Recovery policies

| Policy | Type | Cap | Rate |
|---|---|---:|---:|
| P0 | None | 0 h | 0 |
| P1 | Fixed | 6 h | N/A |
| P2 | Fixed | 12 h | N/A |
| P3 | Proportional | 6 h | 0.25 |
| P4 | Proportional | 12 h | 0.50 |

## Interpretation

The model is a deterministic recursive simulation
and policy comparison framework.

It is not a mathematical optimization solver,
a vessel routing optimizer or a validated physical
speed-recovery model.

The elapsed-time constraint is a mathematical
sensitivity bound, not verified operational slack.

The adaptive model is an additional sensitivity
experiment rather than a replacement for the
original research formulation.
