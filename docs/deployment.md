# Deployment

A RelayDroid node is one Android phone plus one agent host. Deployment is
done when the node **survives the night and the next morning's check** —
not when the installer finishes.

## 0. Hardware

- A spare Android phone, Android 10+ (Android 13+ preferred). A cracked
  screen is fine; a dying battery is not — the node lives on a charger.
- Any host for the agent side: a cloud VM works and is what we use.
  Notably, **no always-on PC is required anywhere in the design.**

## 1. On-phone control agent

Install an accessibility-based control agent on the phone. We build on
[Mobilerun Portal](https://github.com/droidrun/mobilerun); a
[FIRERPA](https://github.com/firerpa/firerpa) service is the deeper
second channel (UI tree, fast screenshots, IME control). Follow the
upstream projects' install guides, then set:

- [ ] Accessibility service: ON, Developer Mode: ON
- [ ] Local API: HTTP on, WebSocket on (bind to localhost/mesh only)
- [ ] Battery: **Unrestricted** for the agent (pitfall #13)
- [ ] Keep Screen Awake: ON; Auto-accept App Installs: ON (if offered)
- [ ] Floating window / overlay permission: allowed
- [ ] Do **not** enable the agent's cloud relay features — the mesh
      (step 2) is the only remote path, so there is exactly one door
      to audit

## 2. Mesh transport

1. Install Tailscale (or plain WireGuard) on the phone and the host.
2. Record the phone's mesh IP — this is its permanent address.
   (In this repo's code it appears as `<PHONE_MESH_IP>`.)
3. Verify from the host: the agent API answers on its port via the mesh
   IP. If it doesn't answer, fix transport before touching anything
   else (pitfall #1: it is the relay/mesh far more often than the phone).
4. If a TCP relay is needed between host and mesh, run it under
   `code/tunnel_watchdog.py` so it self-heals and logs.

Role note (pitfall #6): a phone that must also carry a proxy VPN for its
traffic cannot carry the mesh VPN at the same time. Give such phones the
"LAN-only" role (reachable via adb on the local network) and put the
mesh on the dedicated workhorse phones.

## 3. Orchestration

1. Create your ops directory; copy `templates/baton.md` into it, one per
   device. Fill in the queue with your work-lines in priority order.
2. Copy `code/baton_keeper.py` next to it; configure paths and thresholds
   at the top of the file.
3. Schedule the keeper every 15 minutes (cron/systemd timer). Its state
   sidecar keeps it from double-nominating across restarts.
4. Write each work-line a taskbook from `templates/line-taskbook.md`:
   scope, red lines, cadence window, what "done" looks like, and where
   reports go. The taskbook is what a new agent (or a new human) reads
   at 3 a.m. — write it like that.

## 4. First-night verification

- [ ] Evening: run one real task end-to-end through the baton
      (take → work → release with handover log)
- [ ] Kill the relay process once; watch the watchdog restore it
- [ ] Turn the phone screen off; confirm the first action of the next
      session is a wake, and observations succeed (pitfall #12)
- [ ] Morning: confirm the agent still answers (battery optimizer test)
- [ ] Confirm the keeper nominated correctly at least once overnight
      or during a forced idle window

If all five pass, the node is in the fleet. If any fail, the failure is
in `docs/pitfalls.md` — it has happened before.
