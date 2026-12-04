# Safety & Operating Rules

These rules are the difference between a fleet and a pile of banned
accounts. They are written for the operator's own devices and accounts,
under the operator's own responsibility.

## 1. Owner-yield (absolute)

If the device shows any input that did not come from the agent — the
screen moving on its own, taps you didn't send, pages changing by
themselves — **the owner is using the device. Stop that second.**

- Stop all control actions. Do not "finish the current step."
- Park the device (home screen if safe, otherwise just let go).
- Report to the coordinator and wait for an explicit all-clear.

The owner's use of their own phone is never an interruption to route
around. It is the highest-priority event in the system.

## 2. The two human-only actions

An agent operating under RelayDroid never performs, alone:

1. **Biometric verification** — face/fingerprint challenges, selfie
   checks, liveness tests.
2. **Payment confirmation** — the final confirm on any money movement,
   purchase, or card binding charge.

Everything else — reading messages and one-time codes the operator has
authorized, typing, installing, configuring, posting per taskbook — is
the agent's job, and asking the human to do the agent's job is its own
failure mode. Draw the line at exactly these two and defend it both ways.

## 3. Human pacing

- No recurring job fires on the hour, on the half hour, or at identical
  minute marks. Every schedule is a **window with a random offset**.
- Actions inside a session have human spacing: read the screen, plan a
  few steps, execute, verify the end state. Neither one-round-trip-per-tap
  (glacial) nor blind full-script blasts (reckless).
- Quiet hours exist and match the operator's timezone and sleep.
- On any platform risk signal — login restrictions, CAPTCHA frequency
  spikes, feature limits — **slow down or stop and report**. Never push
  through a risk wall to make a schedule.

## 4. Handover restoration checklist

When a session ends, the device goes back the way it came:

- [ ] Original IME restored (automation keyboards must not remain default)
- [ ] Apps you opened are closed; pages you opened are closed
- [ ] Device left on the home screen (or the state agreed in the taskbook)
- [ ] Work product is the *only* intended difference
- [ ] Control tunnel/relay left running — infrastructure is not litter,
      and tearing it down "to clean up" breaks the next line's session

## 5. Money discipline

- Spending is confirmed per transaction by the operator — a budget
  approval is not a payment approval.
- Free-trial/card-binding flows: verify today's charge is exactly 0
  before confirming; cancel the subscription and remove the card
  immediately after the benefit lands; verify both on the real page.
- All ledgers record **net** profit: revenue − goods − shipping −
  platform fees − every other actual cost, itemized. Gross numbers are
  fiction.

## 6. Verify before you report

- A result counts when it's read back from the real surface (the public
  page, the order list, the balance screen) — not when the script exits 0.
- Report failures as failures, with the step and the evidence. A blocked
  report with a screenshot of the blockage beats a success claim with a
  thumbnail.
- Deliverables are verified from the receiver's side: right location,
  right format, actually openable. (Pitfall #11 exists because this was
  learned the hard way.)

## 7. Network settings are the operator's

Never change a device's proxy/VPN/node configuration as a side effect of
a task. Connectivity settings are the operator's lifeline to the agent
itself. If a task genuinely needs a network change: separate config,
original preserved, operator approves first. (See pitfall #6.)
