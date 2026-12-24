# Maritime Predictive Intelligence

## Business objective

Estimate vessel port dwell time using historical
observations available at vessel arrival.

## Historical population

- 1,008 reconciled historical call keys
- 178 vessels
- 81 port codes
- 604 schedule-source observations
- 404 additional individual-source observations
- 20 exact overlapping records reconciled

## Validation design

- Development: 796 records
- Final chronological test: 202 records
- Temporal boundary exclusions: 10 records
- Cutoff: 2026-10-11 05:26 UTC
- Three expanding chronological validation folds
- Five-fold vessel-grouped development validation
- Eleven predictive model configurations

## Selected model

Port-specific median with global median fallback.

The selected estimator outperformed the tested
Ridge, Random Forest, XGBoost, shrinkage and
quantile regression configurations on chronological
development validation MAE.

## Verified results

| Metric | Result |
|---|---:|
| Development validation MAE | 10.3941 h |
| Development MAE improvement | 23.2262% |
| Final test MAE | 9.1375 h |
| Final test RMSE | 13.8119 h |
| Final test MAE improvement | 23.263% |
| Final test bias | -0.5781 h |
| Predictions within 12 hours | 76.7327% |
| Seen-vessel MAE | 8.8483 h |
| Unseen-vessel MAE | 11.6302 h |

## Predictive uncertainty

A separate predictor uses 580 proper training
observations and 199 calibration observations.

Seventeen observations crossing the calibration
boundary are excluded.

- Nominal interval coverage: 90%
- Observed test coverage: 91.5842%
- Interval radius: 21.6583 hours
- Mean interval width: 41.0132 hours
- Interval-model test MAE: 9.1626 hours

## Limitations

- Limited historical coverage and port concentration.
- No independent external validation.
- Only 21 chronological test calls from unseen vessels.
- No unseen ports in the chronological test.
- No verified congestion, berth occupancy or cargo data.
- Timestamp provenance limits planned and estimated
  schedule features.
- Prediction interval coverage is not guaranteed under
  temporal drift or vessel dependence.
- Sample-support labels are heuristic.
- Prediction accuracy does not establish financial savings.
- Commercial data redistribution permissions remain
  subject to verification.

## Reproduction

python -m src.maritime_ml.dataset
python -m src.maritime_ml.benchmark
python -m src.maritime_ml.advanced_benchmark
python -m src.maritime_ml.final_evaluation
python -m pytest tests -q

## Development status

Predictive modelling and validation completed.

Stochastic simulation, economic decision support,
agentic orchestration and deployment remain subsequent
development stages.
