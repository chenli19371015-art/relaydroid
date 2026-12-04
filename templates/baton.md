# Baton — <DEVICE NAME>

<!-- One baton file per device. This file is the single source of truth
     for who may touch the device. Keep the machine-readable header lines
     exactly as-is; the keeper parses them. -->

Holder: none
Holder-Since: -
Last-Release: -
Queue: line-a, line-b, line-c
Overdue: -

## Queue notes

<!-- Priority order is set by the operator only. Lines may request a
     change with reasons; they may not edit this list. -->

1. line-a — (why it's first)
2. line-b — (why)
3. line-c — (why it's last)

## Handover log

<!-- Every take and release gets one line. The keeper audits this log;
     a missing entry is an incident, not a typo. -->

- YYYY-MM-DD HH:MM — <line> took the baton for <task>
- YYYY-MM-DD HH:MM — <line> released; done: <summary>; device state: <restored / notes>
