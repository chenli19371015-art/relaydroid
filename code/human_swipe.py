#!/usr/bin/env python3
"""
Human Swipe — swipe paths that don't look like a ruler.

A straight, constant-speed swipe is a machine fingerprint. Human swipes
curve, wobble, accelerate into the middle and ease out. This generator
produces a timed point list along a cubic Bézier curve with perpendicular
jitter and an ease-in-out speed profile, then either:

  - prints the points as JSON (feed them to your engine's drag/inject), or
  - with --adb, replays them as a chain of `adb shell input swipe`
    micro-segments (slower, works anywhere adb works).

Usage:
    python3 human_swipe.py --from 540,1400 --to 540,600 --duration 650
    python3 human_swipe.py --from 100,900 --to 980,900 --adb SERIAL
"""

import argparse
import json
import math
import random
import subprocess
import sys


def bezier(p0, p1, p2, p3, t):
    mt = 1 - t
    x = (mt**3 * p0[0] + 3 * mt**2 * t * p1[0]
         + 3 * mt * t**2 * p2[0] + t**3 * p3[0])
    y = (mt**3 * p0[1] + 3 * mt**2 * t * p1[1]
         + 3 * mt * t**2 * p2[1] + t**3 * p3[1])
    return x, y


def ease_in_out(t: float) -> float:
    return t * t * (3 - 2 * t)  # smoothstep


def generate(start, end, duration_ms, steps=24, jitter_px=6, seed=None):
    rng = random.Random(seed)
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    dist = math.hypot(dx, dy) or 1.0
    # Perpendicular unit vector — control points bow to one random side.
    px, py = -dy / dist, dx / dist
    bow = rng.uniform(0.04, 0.12) * dist * rng.choice([-1, 1])
    c1 = (sx + dx * 0.33 + px * bow, sy + dy * 0.33 + py * bow)
    c2 = (sx + dx * 0.66 + px * bow * 0.6, sy + dy * 0.66 + py * bow * 0.6)

    points = []
    for i in range(steps + 1):
        t = i / steps
        x, y = bezier(start, c1, c2, end, t)
        if 0 < i < steps:  # endpoints stay exact; middle may tremble
            x += rng.uniform(-jitter_px, jitter_px)
            y += rng.uniform(-jitter_px, jitter_px)
        ts = int(ease_in_out(t) * duration_ms)
        points.append({"x": round(x), "y": round(y), "t_ms": ts})
    return points


def replay_adb(points, serial=None):
    base = ["adb"] + (["-s", serial] if serial else [])
    for a, b in zip(points, points[1:]):
        seg_ms = max(10, b["t_ms"] - a["t_ms"])
        subprocess.run(
            base + ["shell", "input", "swipe",
                    str(a["x"]), str(a["y"]), str(b["x"]), str(b["y"]),
                    str(seg_ms)],
            check=False,
        )


def parse_point(s: str):
    x, y = s.split(",")
    return int(x), int(y)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", dest="end", required=True)
    ap.add_argument("--duration", type=int, default=600, help="total ms")
    ap.add_argument("--adb", metavar="SERIAL", default=None,
                    help="replay via adb to this serial (empty string = default device)")
    args = ap.parse_args()

    pts = generate(parse_point(args.start), parse_point(args.end),
                   args.duration)
    print(json.dumps(pts))
    if args.adb is not None:
        replay_adb(pts, args.adb or None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
