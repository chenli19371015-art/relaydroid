#!/usr/bin/env python3
"""
Portal Check — diagnose in the only order that doesn't lie.

    1. relay process / local relay port   (is our own plumbing alive?)
    2. mesh reachability                  (can we reach the phone at all?)
    3. on-phone agent API                 (is the control agent answering?)
    4. screen state                       (asleep is not broken)

Every "phone is dead" report must start here. In our fleet's history,
step 1 was the culprit more often than steps 2–4 combined.

Usage:
    python3 portal_check.py --phone <PHONE_MESH_IP> --agent-port 8080 \
        [--relay-port 18080]
Exit code 0 = agent answering. Otherwise the exit code is the step that
failed (1..3), so schedulers can branch on it.
"""

import argparse
import socket
import sys
import urllib.request


def tcp_open(host: str, port: int, timeout: float = 4.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def http_status(url: str, timeout: float = 5.0):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status
    except Exception as e:  # noqa: BLE001 - report, don't crash
        return f"error: {e}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phone", required=True, help="phone mesh IP")
    ap.add_argument("--agent-port", type=int, default=8080)
    ap.add_argument("--agent-path", default="/status",
                    help="agent health endpoint path (engine-specific)")
    ap.add_argument("--relay-port", type=int, default=None,
                    help="local relay listen port, if a relay is in the path")
    args = ap.parse_args()

    # Step 1: our own relay, if any.
    if args.relay_port is not None:
        ok = tcp_open("127.0.0.1", args.relay_port)
        print(f"1. relay port {args.relay_port}: {'OK' if ok else 'DEAD'}")
        if not ok:
            print("   -> the relay is the problem. Restart it before "
                  "reporting the phone dead.")
            return 1

    # Step 2: mesh reachability to the phone's agent port.
    ok = tcp_open(args.phone, args.agent_port)
    print(f"2. mesh -> {args.phone}:{args.agent_port}: "
          f"{'OK' if ok else 'UNREACHABLE'}")
    if not ok:
        print("   -> transport or phone-side service. Check the mesh "
              "client on the phone, then the agent's battery settings "
              "(pitfall #13).")
        return 2

    # Step 3: agent API answers like an agent, not just a socket.
    url = f"http://{args.phone}:{args.agent_port}{args.agent_path}"
    status = http_status(url)
    print(f"3. agent API {url}: {status}")
    if status != 200:
        print("   -> port open but agent unhealthy; restart the agent "
              "app on the phone.")
        return 3

    print("4. screen state: if observations return black, wake the "
          "device first (pitfall #12) — asleep is not broken.")
    print("RESULT: node healthy.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
