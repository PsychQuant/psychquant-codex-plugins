---
name: pacing-preflight
description: "Apply claude-hot-limit pacing, fan-out, proxy, and retry safety checks manually in Codex. Use at task start, before launching agents or parallel workflows, and immediately after a 429 or 529 rate-limit failure."
---

# Pacing Preflight

Codex does not run the source SessionStart, PreToolUse, or StopFailure hooks automatically. Preserve their safety behavior with this manual gate.

## At task or session start

- Read the `pacing-playbook` skill before designing parallel work.
- If the user opted into the local rate-limit proxy, run `python3 "$PLUGIN_ROOT/proxy/proxy-launcher.py" ensure`. If it cannot start while traffic points at the local proxy, warn immediately; the safe rollback is to remove that base-URL setting and restart the session.
- Treat `$PLUGIN_ROOT/hooks/session-fable-nudge.py`, `$PLUGIN_ROOT/hooks/pacing-guard.py`, and `$PLUGIN_ROOT/hooks/trip-recorder.py` as the canonical source references. They are not automatic Codex hooks.

## Before fan-out

1. If `~/.cache/claude-hot-limit/disabled` exists or `CLAUDE_HOT_LIMIT_OFF=1`, state that pacing protection is disabled.
2. Prefer serial execution. Use parallel work only when independent work materially benefits from it.
3. Use the account-wide ledger `~/.cache/claude-hot-limit/launches.jsonl` (or `CLAUDE_HOT_LIMIT_DATA`) and the same-model bucket. Default guardrails are a 600-second window, at most 3 launches, a 20-second minimum gap, and a 45-second sleep cap. File overrides `max-override` and `min-gap-override` take precedence over environment values.
4. If the rolling-window count is already at the maximum, do not launch another agent or workflow. Continue serially or wait for refill.
5. If the previous launch is too recent, delay until the minimum gap has elapsed, subject to the configured cap.
6. Keep wide fan-out small, probe with one request first, and pin cheaper models where supported. Do not fan out an unpinned workflow from a top-tier, high-cost session.

## After a rate-limit failure

- Honor the server's `retry-after`; an earlier retry is expected to fail.
- Treat 529 overload as a reason to wait, not to hammer retries.
- Preserve the failure evidence and compare it with `rate-state.jsonl` or `trips-raw.jsonl` when present. The source trip recorder is fail-open and observational; do not pretend Codex invoked it automatically.
