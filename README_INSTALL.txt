AGENTIC MARITIME RISK INTELLIGENCE
December 2026

REFERENCE ENVIRONMENT

Python 3.13.9

1. Create a virtual environment

   python -m venv .venv

2. Activate the environment

   macOS/Linux:
   source .venv/bin/activate

   Windows:
   .venv\Scripts\activate

3. Install application and testing dependencies

   python -m pip install --upgrade pip
   python -m pip install -r requirements-dev.txt
   python -m pip check

4. Configure optional AI assistance

   Copy .env.example to .env.

   Configure the supported provider, model and API
   credentials according to .env.example.

   Never commit API credentials.

   External LLM credentials are not required for the
   structured analytical decision workspace.

5. Reproduce the research audit

   python scripts/verify_project.py

6. Run automated tests

   python -m pytest tests -q

   Reference result: 202 passed.

7. Launch the application from the repository root

   python -m streamlit run strait_of_hormuz_v2/app.py

   On macOS/Linux, if repository imports require it:

   PYTHONPATH="$PWD" python -m streamlit run strait_of_hormuz_v2/app.py

8. Open AI Decision Intelligence in the sidebar.

IMPORTANT

The application is a research prototype.
Financial results are hypothetical modeled outcomes.
Human approval is required before implementation.

See docs/agentic-ai-intelligence.md and
docs/release-verification.md for additional information.
