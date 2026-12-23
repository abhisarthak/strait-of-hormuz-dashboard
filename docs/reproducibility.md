# Reproducibility Guide

## Reference environment

Python 3.13.9 on macOS.

## Environment setup

From the repository root:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m pip install -r requirements-research.txt

The requirements-lock.txt file records the installed
audit environment. Cross-platform installation of
the complete snapshot has not been independently tested.

## Independent recovery verification

    python scripts/verify_project.py

Expected results:

- 48,320 replayed experimental records
- Maximum replay error: 0.0
- 13 mathematical validation checks passed
- Primary P2 reduction: approximately 58.98%
- Adaptive P2 reduction: approximately 56.33%

This reproduces recovery experiments from existing
saved experimental inputs, not the complete
upstream raw-data research pipeline.

## Automated testing

    python -m pytest tests -v

## Dashboard

    python -m streamlit run strait_of_hormuz_v2/app.py

The dashboard reads the generated audit CSV files
from outputs/audit.

External intelligence feeds require network access
and depend on third-party availability.

## Historical research

The original numbered research scripts and their
outputs are retained as historical research evidence.

The independent verification pipeline does not
overwrite the original experimental results.
