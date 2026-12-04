#!/usr/bin/env python3
"""
Baton Keeper — watchdog for the RelayDroid Baton Protocol.

Run every ~15 minutes (cron / systemd timer). The keeper owns no device
and does no work itself; it only keeps the baton moving:

  - baton idle too long  -> nominate the queue head (twice, then escalate)
  - holder overrunning    -> nudge once, then escalate
  - quiet hours           -> silence, unless a line is flagged overdue

State lives in a JSON sidecar so the keeper is restart-safe and never
double-nags. Notifications are shell hooks: point NOTIFY_CMD at whatever
your fleet uses (a chat webhook, a file drop, an agent wake-up call).

Baton file format: see templates/baton.md. The keeper reads these lines:
    Holder: <line-name or "none">
    Holder-Since: <ISO-8601 or "-">
    Last-Release: <ISO-8601 or "-">
    Queue: name1, name2, name3
    Overdue: <line-name or "-">
"""

import json
import os
import subprocess
import sys
from datetime import datetime, time as dtime

# ---------------------------------------------------------------- config
BATON_FILE = os.environ.get("BATON_FILE", "./baton.md")
STATE_FILE = os.environ.get("BATON_STATE", "./baton-keeper-state.json")
IDLE_THRESHOLD_MIN = int(os.environ.get("IDLE_THRESHOLD_MIN", "20"))
NOMINATE_TIMEOUT_MIN = int(os.environ.get("NOMINATE_TIMEOUT_MIN", "25"))
OVERRUN_LIMIT_MIN = int(os.environ.get("OVERRUN_LIMIT_MIN", "120"))
QUIET_START = dtime(1, 0)   # local time
QUIET_END = dtime(6, 0)
# Notification hook: receives one argument, the message text.
# Example: NOTIFY_CMD="/path/to/notify.sh"
NOTIFY_CMD = os.environ.get("NOTIFY_CMD", "")


def now() -> datetime:
    return datetime.now().astimezone()


def parse_iso(value: str):
    if not value or value.strip() == "-":
        return None
    try:
        return datetime.fromisoformat(value.strip())
    except ValueError:
        return None


def read_baton(path: str) -> dict:
    fields = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if ":" in line and not line.startswith("#"):
                key, _, val = line.partition(":")
                fields[key.strip().lower()] = val.strip()
    queue = [q.strip() for q in fields.get("queue", "").split(",") if q.strip()]
    return {
        "holder": fields.get("holder", "none"),
        "holder_since": parse_iso(fields.get("holder-since", "-")),
        "last_release": parse_iso(fields.get("last-release", "-")),
        "queue": queue,
        "overdue": fields.get("overdue", "-"),
    }


def load_state() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state: dict) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, default=str)


def notify(message: str) -> None:
    print(message)
    if NOTIFY_CMD:
        subprocess.run([NOTIFY_CMD, message], check=False)


def in_quiet_hours(t: datetime) -> bool:
    return QUIET_START <= t.time() < QUIET_END


def main() -> int:
    baton = read_baton(BATON_FILE)
    state = load_state()
    t = now()
    quiet = in_quiet_hours(t)
    overdue_active = baton["overdue"] not in ("-", "", "none")

    if baton["holder"] in ("none", "", "-"):
        # ---- baton is free ------------------------------------------------
        last = baton["last_release"]
        if last is None:
            return 0  # nothing has ever run; nothing to judge
        idle_min = (t - last).total_seconds() / 60
        if idle_min < IDLE_THRESHOLD_MIN:
            return 0
        if quiet and not overdue_active:
            return 0  # silence is a feature
        if not baton["queue"]:
            return 0

        head = baton["overdue"] if overdue_active else baton["queue"][0]
        last_nom = parse_iso(state.get("last_nomination_at", "-"))
        nom_count = state.get("nomination_count", 0)

        if last_nom is None or (t - last_nom).total_seconds() / 60 >= NOMINATE_TIMEOUT_MIN:
            if nom_count >= 2:
                if not state.get("escalated"):
                    notify(f"[baton] ESCALATE: baton idle {idle_min:.0f} min, "
                           f"'{head}' nominated twice with no takeover.")
                    state["escalated"] = True
            else:
                notify(f"[baton] NOMINATE: '{head}' take the baton "
                       f"(idle {idle_min:.0f} min).")
                state["last_nomination_at"] = t.isoformat()
                state["nomination_count"] = nom_count + 1
    else:
        # ---- baton is held -------------------------------------------------
        state["last_nomination_at"] = None
        state["nomination_count"] = 0
        state["escalated"] = False
        since = baton["holder_since"]
        if since is not None:
            held_min = (t - since).total_seconds() / 60
            if held_min >= OVERRUN_LIMIT_MIN and not state.get("nudged"):
                if not quiet:
                    notify(f"[baton] NUDGE: '{baton['holder']}' has held the "
                           f"baton {held_min:.0f} min (limit {OVERRUN_LIMIT_MIN}).")
                state["nudged"] = True
            if held_min < OVERRUN_LIMIT_MIN:
                state["nudged"] = False

    save_state(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
