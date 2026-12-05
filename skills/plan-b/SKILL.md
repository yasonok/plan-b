---
name: plan-b
description: Diagnoses which layer broke when a tool fails and picks a fallback instead of retrying the same call.
---

# plan-b

A tool fails. The agent retries the same call. It fails again. The quota
is gone and nothing was learned. This skill diagnoses which layer broke
first, then picks a fallback. It never retries the same call blind.

## When to use

- A tool call failed and you are about to retry it.
- The same call has failed twice.
- A session, a bridge, or a service reports a status you do not trust.

## When not to use

- The failure is a typo in your own input. Fix the input.
- You already know the layer and the fallback. Just do it.

## Method

1. Write down the failure: the tool, the error message, and the error
   code. No diagnosis without the exact error.
2. Find the layer. Match the error against the table, in order:
   - 429, or "rate limit" in the message — the quota layer.
   - 404 with "session" in the message — the agent session layer.
   - 403 — the auth or region layer.
   - "interrupted" in the message — the bridge layer. The status may be
     wrong; check the session's real output and files before you decide.
   - "timeout" or "timed out" — the network layer.
   - Anything else — unknown.
3. Pick the fallback for that layer:
   - Quota: wait and back off. Switch to another agent. Do not retry.
   - Agent session: open a new session. Brief it from the one-brief.
     Do not try to resume the dead session.
   - Auth or region: check the credential or the region limit. Switch to
     a tool without that restriction.
   - Bridge: check the real output and the files first. The status lies.
   - Network: retry once after a short wait. If it fails again, switch
     transport.
   - Unknown: ask the user. Do not retry blind.
4. Run the fallback. If it fails too, go back to step 2 with the new
   error. One fallback at a time. Never stack two changes and guess which
   one worked.

## Rules

- Two failures of the same call means the call is wrong, not unlucky.
- A status message is a claim, not a fact. Check the files.
- The network layer is the only one that earns a retry, and only once.

## Worked example

Fixture: `tests/fixtures/plan-b/failures.json` — five failures: a 429
rate limit, a 404 dead session, a 403, an "interrupted" bridge report,
and a timeout.

Run: `python skills/plan-b/scripts/diagnose.py tests/fixtures/plan-b/failures.json`

Expected output (`tests/fixtures/plan-b/expected-diagnoses.json`): five
diagnoses, one per layer — quota, agent session, auth or region, bridge,
network. Only the network diagnosis allows a retry, and only once.
