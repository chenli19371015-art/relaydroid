# RelayDroid

**Unattended, multi-line Android operations for AI agents — the phone is the computer.**

RelayDroid is an operations framework for running AI agents on real Android phones,
24 hours a day, with no desktop tethered and no human watching the screen.
It was distilled from months of running a small fleet of phones as production
workers (e-commerce operations, content operations, account maintenance) and
from every failure that fleet produced along the way.

> Most phone-control tools are built for a human sitting at a computer,
> watching one phone, approving each risky tap. RelayDroid is built for the
> opposite case: **many work-lines sharing a few phones, nobody watching,
> the computers all switched off.**

## Why this exists

Desktop-tethered tools (ADB bridges, MCP gateways on a PC) have three structural
problems for unattended work:

1. **The PC is a single point of failure.** It sleeps, reboots, gets switched
   off to save power — and every phone goes dark with it.
2. **One operator, one phone, one task.** There is no scheduling discipline
   for *N* work-lines contending for *M* devices.
3. **The rules live in prompts.** "Don't touch payments" as a sentence in a
   system prompt is not an engineering control.

RelayDroid's answer:

- **Phone-resident control.** The control agent lives *on the phone*
  (accessibility-based agent + a local automation service). The phone is
  reachable directly over a mesh VPN from wherever the AI runs — cloud VM,
  laptop, another phone. No PC in the loop.
- **The Baton Protocol.** A single-writer token ("the baton") per device,
  a priority queue of work-lines, and a keeper process that notices an idle
  baton and nominates the next line — so devices never sit idle waiting for
  somebody's cron to wake up, and two lines never fight over one screen.
- **Rules as operating procedure, not prompts.** Owner-yield (if the device
  owner touches the device, the agent stops *that second*), human pacing
  (randomized schedules, quiet hours), state restoration on handover
  (put the keyboard, apps and home screen back the way you found them),
  and a short list of things an agent must never do alone
  (biometric verification, payment confirmation).

## What's in this repo

| Path | What it is |
|---|---|
| `docs/architecture.md` | The four-layer architecture and the reasoning behind each layer |
| `docs/baton-protocol.md` | The scheduling protocol: baton file format, queue discipline, keeper watchdog |
| `docs/safety-rules.md` | The operating rules: owner-yield, human pacing, red lines, handover checklist |
| `docs/pitfalls.md` | **The field manual of failures** — every pitfall we actually hit, what it looked like, and the fix |
| `docs/deployment.md` | Step-by-step deployment on a spare Android phone |
| `code/baton_keeper.py` | Reference implementation of the keeper watchdog |
| `code/tunnel_watchdog.py` | Self-healing TCP relay for reaching phones behind NAT, with health checks |
| `code/portal_check.py` | Health probe for the on-phone control agent (checks the relay *before* blaming the phone) |
| `code/human_swipe.py` | Human-like swipe path generator (Bézier curve + jitter + variable timing) |
| `templates/baton.md` | The baton state file template |
| `templates/line-taskbook.md` | Taskbook template for one work-line (scope, red lines, cadence, reporting) |

## Quick start

1. Take a spare Android 10+ phone. Install an accessibility-based control
   agent (see `docs/deployment.md` — we build on open-source engines,
   credited below).
2. Join the phone and your agent host to the same mesh VPN
   (Tailscale/WireGuard). Note the phone's mesh IP.
3. Copy `templates/baton.md` to your ops directory, list your work-lines
   in priority order.
4. Run `code/baton_keeper.py` on a 15-minute timer. It keeps the baton moving.
5. Give each work-line a taskbook from `templates/line-taskbook.md`.
   The rules in `docs/safety-rules.md` are not optional decoration —
   they are why the fleet is still alive.

## Built on

RelayDroid is an **orchestration and operations layer**. The on-device
control engines are existing open-source projects, used with gratitude:

- [Mobilerun / DroidRun Portal](https://github.com/droidrun/mobilerun) — accessibility-based phone agent with a local HTTP/WebSocket API
- [FIRERPA](https://github.com/firerpa/firerpa) — Android automation service (UI inspection, input, screenshots)

RelayDroid itself — the baton protocol, keeper, relay watchdog, pacing and
safety rules, deployment and pitfall docs — is original work from our fleet.

## Status

Battle-tested in production on a small fleet for months; the code here is a
sanitized reference implementation of the live system (all addresses, tokens
and accounts replaced with placeholders). Expect rough edges; issues and
PRs welcome.

## License

MIT — see `LICENSE`.

---

*RelayDroid — 让闲置安卓机成为 AI 的无人值守生产线。*
