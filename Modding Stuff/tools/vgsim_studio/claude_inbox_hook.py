"""Claude Code hook: tells Claude about vgsim Studio reports the player sent and Claude has not answered yet.

    python -E -X utf8 claude_inbox_hook.py SessionStart        every unanswered report (a new session starts knowing)
    python -E -X utf8 claude_inbox_hook.py UserPromptSubmit    only reports sent since the last time it told Claude

Configured in I:/Dear Days 2 Modded/.claude/settings.local.json. Reads the hook input JSON on stdin (prompt, source);
prints a hookSpecificOutput.additionalContext JSON, or nothing when there is nothing new. A report is unanswered while
its folder has meta.json with "sent" and no claude_reply.md. What was already announced is kept in
vgsim_reports/.claude_announced.json (report id -> the "sent" time it was announced for), so a report sent again is
announced again. Messages from other Claude sessions (cross-session messages, side-session events) never trigger it.
Never fails the prompt: any error prints nothing and exits 0.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[2] / "vgsim_reports"     # Modding Stuff/vgsim_reports
STATE = REPORTS / ".claude_announced.json"


def unanswered():
    out = []
    if not REPORTS.is_dir():
        return out
    for d in sorted(REPORTS.iterdir()):
        meta_p = d / "meta.json"
        if not d.is_dir() or not meta_p.exists() or (d / "claude_reply.md").exists():
            continue
        try:
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if meta.get("sent"):
            out.append((d, meta))
    return out


def main():
    event = sys.argv[1] if len(sys.argv) > 1 else "UserPromptSubmit"
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        data = {}
    prompt = str(data.get("prompt") or "")
    if event == "UserPromptSubmit" and ("<cross-session-message" in prompt or "<side-sessions-event>" in prompt):
        return
    try:
        state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    except (OSError, ValueError):
        state = {}
    items = unanswered()
    if event != "SessionStart":
        items = [(d, m) for d, m in items if state.get(d.name) != m.get("sent")]
    if not items:
        return
    lines = [f"vgsim Studio: the player sent {len(items)} report(s) to Claude that are not answered yet "
             "(Modding Stuff/vgsim_reports/FOR_CLAUDE.md). The session the player is talking to handles them: read "
             "each report.md, act on the player's note, then write your answer to claude_reply.md in that report's "
             "folder (Studio shows it to the player and marks the report answered). Mention them to the player if "
             "the current request is about something else."]
    for d, m in items:
        lines.append(f"- {m.get('title')} ({m.get('kind')}): {d / 'report.md'}"
                     + (f" | player's note: {m.get('note')}" if m.get("note") else "")
                     + (f" | result: {m.get('summary')}" if m.get("summary") else ""))
    for d, m in items:
        state[d.name] = m.get("sent")
    try:
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    except OSError:
        pass
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": "\n".join(lines)}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:                                  # noqa: BLE001 - a hook must never block the player's prompt
        pass
    sys.exit(0)
