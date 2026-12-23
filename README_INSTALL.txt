STRAIT OF HORMUZ
MARITIME INTELLIGENCE AND RESEARCH DASHBOARD
December 2026 Audited Research Release

1. Create a Python virtual environment

   python -m venv .venv

2. Activate the environment

   macOS/Linux:
   source .venv/bin/activate

   Windows:
   .venv\Scripts\activate

3. Install dependencies

   python -m pip install -r requirements.txt
   python -m pip install -r requirements-research.txt

4. Reproduce the independent research audit

   python scripts/verify_project.py

5. Run automated tests

   python -m pytest tests -v

6. Launch the dashboard

   python -m streamlit run strait_of_hormuz_v2/app.py

REFERENCE ENVIRONMENT

Python 3.13.9
See requirements-lock.txt for the audit environment.

VERIFIED RESEARCH RESULTS

Primary simulated delay reduction: 58.98%
Fixed-credit bounded reduction: 55.18%
Adaptive bounded reduction: 56.33%

Independent replay: 48,320 records
Primary replay mismatches: 0
Mathematical validation: 13/13
Automated tests: 31 passed

IMPORTANT

Research results are hypothetical simulation outcomes,
not measured real-world operational improvements.

External intelligence feeds depend on source availability.

See docs/reproducibility.md and docs/limitations.md
for further information.
