"""Keep the published evaluation scores reproducible in the existing test suite."""
import json
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("filename", "exact", "misses"),
    [
        ("qwen36-historical.json", 9, 0),
        ("nemotron3nanoomni-historical.json", 15, 2),
        ("qwen-dgx-2026-11-30.json", 8, 1),
    ],
)
def test_published_scores(filename, exact, misses):
    folder = Path(__file__).resolve().parents[1] / "evaluations/workflow-governance"
    output = subprocess.check_output([sys.executable, "score.py", filename], cwd=folder)
    assert json.loads(output) == {
        "cases": 20,
        "exact": exact,
        "rubric_misses": misses,
        "missing_or_invalid_approval": 0,
    }
