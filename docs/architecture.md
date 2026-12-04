# Architecture

RelayDroid is four layers. Each layer exists because the layer below it
failed in production at least once.

```
┌─────────────────────────────────────────────────────────────┐
│  L4  OPERATING RULES                                        │
│  owner-yield · human pacing · red lines · handover restore  │
├─────────────────────────────────────────────────────────────┤
│  L3  ORCHESTRATION — the Baton Protocol                     │
│  one baton per device · priority queue of work-lines ·      │
│  keeper watchdog nominates the next line when idle          │
├─────────────────────────────────────────────────────────────┤
│  L2  TRANSPORT — mesh-direct                                │
│  WireGuard/Tailscale mesh · self-healing relays ·           │
│  "check the relay before you blame the phone"               │
├─────────────────────────────────────────────────────────────┤
│  L1  CONTROL — phone-resident                               │
│  accessibility agent (HTTP/WS API on the phone) ·           │
│  automation service (UI tree, input, screenshots) · adb     │
└─────────────────────────────────────────────────────────────┘
```

## L1 — Control: the phone is the computer

The control agent runs **on the phone itself**:

- An accessibility-based agent exposes a local HTTP/WebSocket API
  (observe screen, tap, swipe, type, launch apps). It survives reboots
  and needs no host.
- A deeper automation service (FIRERPA-style) adds UI-tree inspection,
  fast screenshots and IME control.
- `adb` is the fallback and the recovery path, never the main channel —
  adb daemons die with their parent shells, wireless-debug ports rotate,
  and OEM ROMs gate installs. (See `pitfalls.md` — all three happened.)

Design rule: **if a control path requires a specific PC to be awake, it is
a demo, not infrastructure.**

## L2 — Transport: mesh-direct, relay-aware

Phones and agent hosts join one mesh VPN (Tailscale or plain WireGuard).
Every phone has a stable mesh IP; the agent talks to the phone directly,
from a cloud VM, a laptop, anywhere.

Where a relay/forwarder is unavoidable (double NAT, carrier quirks), the
relay is a *supervised* process with health checks and auto-restart —
because the single most common "phone is dead" report in our history was
actually "the relay process died silently three hours ago."

Design rule: **diagnose transport before device, every time.** The probe
in `code/portal_check.py` encodes the order: relay → mesh → agent API →
screen state.

## L3 — Orchestration: the Baton Protocol

Devices are scarce; work-lines are many. RelayDroid schedules them with a
physical-world metaphor that turned out to be exactly right: a **baton**.

- One baton per device. Whoever holds it, works. Nobody else touches the
  device — two agents driving one screen is a guaranteed wreck.
- Work-lines queue in a fixed priority order set by the operator.
- A **keeper** process wakes every ~15 minutes. If the baton has been
  idle longer than a threshold, it nominates the queue head. If a holder
  overruns, it nudges once, then escalates to the operator.
- Every handover is written into the baton file: who, when, what for,
  what state the device was left in.

Full spec: `docs/baton-protocol.md`. Reference keeper: `code/baton_keeper.py`.

## L4 — Operating rules

The layer that keeps accounts and devices alive:

- **Owner-yield.** If the device shows input that isn't ours, the owner
  picked it up. Stop mid-action, put the device down, report. Never
  "finish this one step first."
- **Human pacing.** No fixed-minute schedules, no on-the-hour runs.
  Every recurring job randomizes inside its window and keeps quiet hours.
  Fleets that tick like clocks get flagged like clocks.
- **Red lines.** Biometric/face verification and payment confirmation are
  the human's, always. Everything else is the agent's job.
- **Restore on handover.** Automation keyboards replace the user's IME;
  apps get left open; pages get left mid-form. Handing back means
  restoring: original IME, apps closed, home screen up. The control
  tunnel stays — infrastructure is not litter.

Full text: `docs/safety-rules.md`.

## What RelayDroid is not

- Not a phone-control engine — it orchestrates existing engines.
- Not a device farm for rented third-party accounts. It runs *your*
  phones, with *your* operator's rules, under *your* responsibility.
- Not a bypass tool. If a platform's rules forbid automation, that is a
  business decision for the operator, and no architecture fixes it.
