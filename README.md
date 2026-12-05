# plan-b

Diagnoses which layer broke when a tool fails and picks a fallback instead of retrying the same call.

The skill itself is [`skills/plan-b/SKILL.md`](skills/plan-b/SKILL.md).

## The failure mode: The tool breaks

A tool fails. The agent retries the same call. It fails again. The quota is gone and nothing was learned.

## What it does

plan-b diagnoses which layer broke first, then picks a fallback. It never retries the same call blind. Match the error against the layer table in order — quota (429), agent session (404), auth or region (403), bridge ("interrupted" — the status may be wrong, check the real output first), network (timeout), unknown — and run that layer's fallback, one at a time. The network layer is the only one that earns a retry, and only once.

## Installation (30-second setup)

```bash
git clone https://github.com/yasonok/plan-b.git
cd plan-b
cp -r skills/* ~/.claude/skills/
```

That is it. The skill is one folder with a `SKILL.md` file. Copy it into
your skills directory and it is ready.

To run the checks that prove the worked example works:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
.venv/bin/ruff check .
```

## Worked example

Fixture: `tests/fixtures/plan-b/failures.json` — five failures: a 429 rate limit, a 404 dead session, a 403, an "interrupted" bridge report, and a timeout.

Run: `python skills/plan-b/scripts/diagnose.py tests/fixtures/plan-b/failures.json`

Expected output (`tests/fixtures/plan-b/expected-diagnoses.json`): five diagnoses, one per layer — quota, agent session, auth or region, bridge, network. Only the network diagnosis allows a retry, and only once.

## License

MIT. See [LICENSE](LICENSE).
