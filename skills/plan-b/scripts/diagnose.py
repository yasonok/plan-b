"""plan-b: diagnose a tool failure and pick a fallback.

Matches each failure against the layer table, in order. Never
recommends a blind retry of the same call; only the network layer
earns one retry, after a short wait. Prints a JSON report.
"""

import json
import sys
from pathlib import Path

LAYERS = (
    ("quota", "wait and back off; switch to another agent; do not retry", False),
    (
        "agent session",
        "open a new session and brief it from the one-brief; "
        "do not try to resume the dead session",
        False,
    ),
    (
        "auth or region",
        "check the credential or the region limit; "
        "switch to a tool without that restriction",
        False,
    ),
    (
        "bridge",
        "check the session's real output and files first; the status may be wrong",
        False,
    ),
    (
        "network",
        "retry once after a short wait; if it fails again, switch transport",
        "once after a short wait",
    ),
    ("unknown", "ask the user; do not retry blind", False),
)


def diagnose(failure: dict) -> dict:
    error = failure["error"].lower()
    code = failure.get("code")
    if code == 429 or "rate limit" in error:
        layer = "quota"
    elif code == 404 and "session" in error:
        layer = "agent session"
    elif code == 403:
        layer = "auth or region"
    elif "interrupted" in error:
        layer = "bridge"
    elif "timeout" in error or "timed out" in error:
        layer = "network"
    else:
        layer = "unknown"
    _, fallback, retry = next(item for item in LAYERS if item[0] == layer)
    return {
        "id": failure["id"],
        "layer": layer,
        "fallback": fallback,
        "retry_same_call": retry,
    }


def main() -> int:
    failures = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    report = {"diagnoses": [diagnose(f) for f in failures]}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
