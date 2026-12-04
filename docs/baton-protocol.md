# The Baton Protocol

Scheduling for shared devices, built from one observation: **work-lines
are polite, queues are honest, and only an explicit token prevents both
starvation and collision.**

## Concepts

- **Device** — one physical phone. Gets exactly one baton.
- **Baton** — a state file (see `templates/baton.md`). It records the
  current holder, since when, for what, and the handover history.
  The file is the single source of truth; chat messages are not.
- **Work-line** — an independent operation (a shop, a content account, a
  maintenance routine) with its own taskbook and its own schedule.
- **Queue** — the operator's fixed priority order of work-lines for this
  device. Priority is a business decision; the protocol just enforces it.
- **Keeper** — a small watchdog process, owned by no line, that keeps the
  baton moving. Reference implementation: `code/baton_keeper.py`.

## The rules

1. **Take before you touch.** A line may operate the device only after
   writing itself in as holder. No baton, no taps. No exceptions for
   "just one quick look" — quick looks are how double-driving starts.
2. **Write the handover.** Releasing the baton means logging: end time,
   what was done, what state the device is in (see the restore checklist
   in `docs/safety-rules.md`).
3. **Idle is a bug.** If the baton is free and any line has pending work,
   the device should be working within one keeper cycle (~15 min).
4. **Overrun is a nudge, then an escalation.** A holder past its soft
   limit gets one reminder in its own channel. Past the hard limit, the
   keeper escalates to the operator. The keeper never seizes the device
   mid-task — a seized device mid-form is worse than a slow one.
5. **Owner outranks protocol.** If the device owner starts using the
   device, the holder yields immediately (see safety rules). The baton
   is marked `yielded`, and the line re-queues. The owner's hands are
   not a scheduling event to optimize around; they are a stop sign.

## Keeper algorithm

```
every 15 minutes:
    read baton file
    if holder is empty:
        idle_for = now - last_release_time
        if idle_for >= IDLE_THRESHOLD (default 20 min):
            nominate queue head  (notify in that line's channel)
            record nomination time
            if no takeover within NOMINATE_TIMEOUT (default 25 min):
                nominate again, once
            if still no takeover:
                escalate to operator (once), then stay quiet
    if holder is set:
        held_for = now - holder_since
        if held_for >= OVERRUN_LIMIT (default 2 h) and not yet nudged:
            nudge the holder once
    quiet hours (default 01:00–06:00 local):
        no nominations or nudges unless a line is flagged overdue —
        silence is also a feature
```

State (last nomination, nudges sent) is kept in a small JSON sidecar so
the keeper is stateless across restarts and never double-nags.

## Priority changes

The queue order lives at the top of the baton file and is edited only by
the operator. Lines may *request* reprioritization with reasons; they may
not edit the queue. (In our fleet: revenue lines first, job-search lines
last — the operator's call, reviewed when it stops making sense.)

## Failure modes this protocol killed

- **The 2-hour idle device** (pitfall #7): lines waiting for their own
  cron while work piled up. Killed by keeper nomination.
- **Double-driving** (pitfall #14): two lines, one screen. Killed by
  take-before-you-touch plus keeper audit.
- **The forgotten holder**: a line crashed mid-task and never released.
  Killed by the overrun nudge + operator escalation, which surfaces the
  corpse within one cycle instead of at the next morning's standup.
