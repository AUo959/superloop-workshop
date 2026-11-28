import subprocess
import sys
from pathlib import Path


def test_demo_smoke():
    cwd = Path(__file__).resolve().parents[2]
    result = subprocess.run(
        [sys.executable, "-m", "pdp_v2_mvp.demo"],
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "PDP v2 MVP Demo" in result.stdout
    assert "Metric Compliance" in result.stdout
