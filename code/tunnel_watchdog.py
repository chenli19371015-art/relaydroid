#!/usr/bin/env python3
"""
Tunnel Watchdog — a supervised TCP relay with health checks.

Why this exists (pitfall #1): the most common "the phone is dead" report
in our fleet was actually "the relay process died silently hours ago."
So the relay is never a naked background process again: it health-checks
itself, logs drops, and is meant to run under a supervisor (systemd,
cron @reboot + keeper, etc.) that restarts it on exit.

Usage:
    LISTEN_PORT=18080 TARGET_HOST=<PHONE_MESH_IP> TARGET_PORT=8080 \
        python3 tunnel_watchdog.py

Multiple relays: run one instance per (listen, target) pair.
"""

import os
import socket
import sys
import threading
import time

LISTEN_HOST = os.environ.get("LISTEN_HOST", "127.0.0.1")
LISTEN_PORT = int(os.environ.get("LISTEN_PORT", "18080"))
TARGET_HOST = os.environ.get("TARGET_HOST", "127.0.0.1")
TARGET_PORT = int(os.environ.get("TARGET_PORT", "8080"))
HEALTH_INTERVAL_S = int(os.environ.get("HEALTH_INTERVAL_S", "60"))
CONNECT_TIMEOUT_S = float(os.environ.get("CONNECT_TIMEOUT_S", "5"))


def log(msg: str) -> None:
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def pipe(src: socket.socket, dst: socket.socket) -> None:
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        for s in (src, dst):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def handle(client: socket.socket) -> None:
    try:
        upstream = socket.create_connection(
            (TARGET_HOST, TARGET_PORT), timeout=CONNECT_TIMEOUT_S
        )
    except OSError as e:
        log(f"upstream connect failed {TARGET_HOST}:{TARGET_PORT}: {e}")
        client.close()
        return
    threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
    threading.Thread(target=pipe, args=(upstream, client), daemon=True).start()


def health_loop() -> None:
    """Probe the target directly; a relay that can't reach its target
    should say so loudly in the log instead of failing silently."""
    while True:
        try:
            with socket.create_connection(
                (TARGET_HOST, TARGET_PORT), timeout=CONNECT_TIMEOUT_S
            ):
                pass
            log(f"health OK -> {TARGET_HOST}:{TARGET_PORT}")
        except OSError as e:
            log(f"health FAIL -> {TARGET_HOST}:{TARGET_PORT}: {e}")
        time.sleep(HEALTH_INTERVAL_S)


def main() -> int:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((LISTEN_HOST, LISTEN_PORT))
    server.listen(64)
    log(f"relay {LISTEN_HOST}:{LISTEN_PORT} -> {TARGET_HOST}:{TARGET_PORT}")
    threading.Thread(target=health_loop, daemon=True).start()
    try:
        while True:
            client, addr = server.accept()
            log(f"conn from {addr}")
            threading.Thread(target=handle, args=(client,), daemon=True).start()
    except KeyboardInterrupt:
        log("stopped by operator")
        return 0


if __name__ == "__main__":
    sys.exit(main())
