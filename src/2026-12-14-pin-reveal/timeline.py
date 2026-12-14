"""Shared timeline for the pin-reveal reel (seconds, 30 fps)."""
import math
FPS = 30
T_END = 22.5
XF = 0.5                       # crossfade back to frame 1 for the loop
# (R, start, rise_end, hold_end)  — a stage sinks into the bed in the 0.5 s after hold_end
STAGES = [(8, -0.4, 1.0, 2.2), (16, 2.7, 4.0, 8.4), (32, 8.9, 10.4, 14.4), (64, 14.9, 17.0, T_END + 1)]
SINK = 0.45
FINAL = "4,096"

def stage_at(t):
    for i, (R, a, b, c) in enumerate(STAGES):
        nxt = STAGES[i + 1][1] if i + 1 < len(STAGES) else 1e9
        if t < nxt: return i
    return len(STAGES) - 1

def ss(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def spring(u):
    if u <= 0: return 0.0
    if u >= 1.6: return 1.0
    return 1 - math.exp(-5.5 * u) * math.cos(9.0 * u)

def camera(t):
    """slow push-in with a small swing (degrees, distance)"""
    u = t / T_END
    return 36 - 3 * u, 7.25 - 0.55 * u, -5 + 10 * ss(u)
