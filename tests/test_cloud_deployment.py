import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "strait_of_hormuz_v2"


def test_cloud_requirements_reference_root():
    requirements = APP_DIR / "requirements.txt"

    assert "-r ../requirements.txt" in requirements.read_text()
    assert (APP_DIR / "../requirements.txt").resolve().is_file()


def test_cloud_application_import_resolution():
    source = (APP_DIR / "app.py").read_text()

    marker = "import os, json"
    assert marker in source

    bootstrap = source.split(marker, 1)[0]

    script = (
        "__file__ = " + repr(str(APP_DIR / "app.py")) + "\n"
        + bootstrap
        + "\nfrom services.decision_workspace "
        + "import render_decision_workspace\n"
        + "assert callable(render_decision_workspace)\n"
        + "print('CLOUD_IMPORT_OK')\n"
    )

    env = os.environ.copy()
    env.pop("PYTHONPATH", None)

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=APP_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )

    assert result.returncode == 0, result.stderr
    assert "CLOUD_IMPORT_OK" in result.stdout
