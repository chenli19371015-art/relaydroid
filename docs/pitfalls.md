# Pitfalls — the field manual

Every entry below cost us real time, a real account, or a real scolding.
Format: what it looked like → what it actually was → the fix that stayed.

---

## 1. "The phone is offline" — no, the relay died

**Looked like:** Phone unreachable for hours; field reports blamed the
phone's network, its VPN app, its battery.
**Actually:** The TCP relay process on the agent host had died silently.
The phone was fine the whole time.
**Fix:** Probe order is law: relay process → mesh link → agent API →
device. Never file a "device dead" report before step 1 passes.
`code/portal_check.py` and `code/tunnel_watchdog.py` exist because of this.

## 2. adb works in my test, dies in production

**Looked like:** adb commands succeed interactively, then the scheduled
job can't connect.
**Actually:** The adb daemon is a child of the session that started it.
SSH session ends → daemon dies → next session starts from zero.
**Fix:** `adb connect` and the actual work must happen inside **one**
session, start to finish. Never split "connect" and "operate" across
sessions or processes.

## 3. The wireless-debugging port is a moving target

**Looked like:** Script hard-codes port 43721; works Monday, refused
Wednesday.
**Actually:** Android regenerates the wireless-debugging port every time
the feature is toggled. It is a per-session value, not a config.
**Fix:** Read the current port at runtime (from the device UI or the
pairing record) at the start of every session. Never persist it as a
constant.

## 4. The keyboard betrayal

**Looked like:** Task completes perfectly. Hours later the owner picks up
the phone to type — and can't: the default IME is now the automation
keyboard, which is useless for a human.
**Actually:** Automation text injection swaps the system IME and nothing
swaps it back.
**Fix:** Handover checklist, item one: **restore the owner's original
IME**. Then close your apps, return to the home screen. Hand back the
phone in the state you received it — the only thing you may leave behind
is the work product itself. (The control tunnel is infrastructure:
leave it running. Restoration ≠ teardown.)

## 5. OEM ROMs block adb installs

**Looked like:** `INSTALL_FAILED_USER_RESTRICTED` even with "install via
USB" enabled in developer options (MIUI is the famous case).
**Actually:** Several OEM ROMs route installs through their own on-device
installer with extra consent screens that adb cannot click.
**Fix:** Drive the on-device installer GUI itself: open the APK with the
system installer, walk the consent screens, use the "install once"
authorization in the overflow menu when offered. It is slower and it
works every time.

## 6. One VPN slot, two tenants

**Looked like:** Phone control dies whenever the proxy app connects;
proxy dies whenever the control mesh connects.
**Actually:** Android allows exactly **one** active VPN. A mesh VPN
(control) and a proxy VPN (traffic routing) evict each other.
**Fix:** Role separation, decided once and written down: the *workhorse*
phone carries the control mesh; the *daily-driver* phone keeps its proxy
and is reached only over LAN/adb when co-located. Never design a flow
that needs both VPNs on one device.

## 7. The idle baton (everyone is polite, nothing moves)

**Looked like:** A device sat idle for over two hours in the middle of a
workday while five work-lines had pending tasks.
**Actually:** Each line only checked the baton when its *own* cron woke,
and each line's cron assumed another line was working. Politeness is not
a scheduler.
**Fix:** A keeper process independent of all lines: every ~15 minutes,
if the baton is idle past a threshold, it **nominates the queue head by
name**. Nomination, not hope. See `docs/baton-protocol.md`.

## 8. Fighting the owner for the device

**Looked like:** Screen moving on its own mid-task; taps landing wrong;
two cursors' worth of chaos.
**Actually:** The owner picked up the phone while the agent was driving
it. Both kept going.
**Fix:** The yield rule is absolute: foreign input on the device =
owner is using it = **stop everything that second**, mid-action, no
"let me finish this step." Park the device, report, wait for an explicit
all-clear. This rule has no exceptions and no appeals.

## 9. Clockwork fleets get flagged

**Looked like:** Accounts accumulating restrictions despite "reasonable"
volumes.
**Actually:** Jobs fired at exactly :00, exactly every 30 minutes,
identical every day. Volume was human; the rhythm was a metronome.
**Fix:** Every recurring job randomizes inside a time window; no
on-the-hour, no fixed intervals, plus quiet hours matched to a human
sleep cycle. Pacing realism beats volume reduction.

## 10. Wrong-exit traffic

**Looked like:** A domestic service hard-blocks logins from the agent's
cloud browser, CAPTCHA walls everywhere.
**Actually:** The request exited through a foreign datacenter IP. The
service wasn't blocking *us*; it was blocking *that geography*.
**Fix:** Route by target, not by convenience: domestic services are
only ever touched from a domestic residential exit (the phone's own
browser is the gold standard). A cloud browser with a foreign exit is
never used for domestic targets, full stop.

## 11. The screenshot that lied

**Looked like:** "Done" reports with a thumbnail screenshot that, at
readable resolution, showed the task half-finished / the file skewed /
the wrong page entirely.
**Actually:** Verification was done at thumbnail scale, or against the
agent's own logs instead of the real surface.
**Fix:** Verify at readable resolution, on the real surface, the way the
receiver will see it. A deliverable isn't delivered until the *receiver*
can open it — files go where the receiver actually looks, in a format
their client renders. "It worked on my side" is not a result.

## 12. Dead screen, dead observations

**Looked like:** Screenshot/observe calls failing or returning black.
**Actually:** The screen was simply asleep.
**Fix:** Wake before you observe. Bake `wakeUp` into the first step of
every session script; treat a black frame as "asleep," not "broken."

## 13. Battery managers eat resident agents

**Looked like:** The on-phone agent works after setup, then stops
responding overnight.
**Actually:** The OEM battery optimizer killed it.
**Fix:** Deployment checklist includes: unrestricted battery for the
agent, keep-screen-awake where appropriate, auto-accept installs,
floating-window permission, and a morning-after verification pass.
Setup isn't done when it installs; it's done when it survives the night.

## 14. Two drivers, one screen

**Looked like:** A task's pages/settings changed mid-run by an invisible
hand; work redone and un-redone.
**Actually:** Two work-lines drove the same device simultaneously —
the baton discipline existed on paper but a line "just quickly" didn't
take it.
**Fix:** Single-holder mutex with no quick exceptions. If you didn't
take the baton and log it, you don't touch the device. The keeper
audits the log; discrepancies are treated as incidents, not typos.
