"""Each skill's worked example runs end to end and matches its golden output."""

import json
import subprocess
import sys
from pathlib import Path


def run_script(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *[str(a) for a in args]],
        capture_output=True,
        text=True,
        check=False,
    )


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_plan_b_example(repo_root: Path) -> None:
    fixtures = repo_root / "tests" / "fixtures" / "plan-b"
    result = run_script(
        repo_root / "skills" / "plan-b" / "scripts" / "diagnose.py",
        fixtures / "failures.json",
    )
    assert result.returncode == 0, result.stderr
    actual = json.loads(result.stdout)
    expected_doc = load_json(fixtures / "expected-diagnoses.json")
    assert actual == expected_doc
    expected = expected_doc["diagnoses"]
    # The skill's core promise: only the network layer earns a retry.
    for diagnosis in expected:
        if diagnosis["layer"] == "network":
            assert diagnosis["retry_same_call"] == "once after a short wait"
        else:
            assert diagnosis["retry_same_call"] is False
