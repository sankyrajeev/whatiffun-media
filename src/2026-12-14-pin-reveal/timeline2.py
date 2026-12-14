"""Timeline v2: one 64x64 pin board; the picture sharpens through 9 block sizes, each a left-to-right wave."""
import math
LEVELS = [3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 20, 24, 32, 48, 64]
FPS, T_END, XF = 30, 17.0, 0.5
T0, T_STEP, T_MOVE = 0.3, 0.95, 0.9          # step i (1..8) starts at T0 + i*T_STEP and takes T_MOVE to sweep across
SUBJECT = "🦉"
def step_start(i): return -0.7 if i == 0 else T0 + i * T_STEP
def step_at(t):
    k = 0
    for i in range(len(LEVELS)):
        if t >= step_start(i) + 0.15: k = i
    return k
def ss(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def spring(u):
    if u <= 0: return 0.0
    if u >= 1.6: return 1.0
    return 1 - math.exp(-5.5 * u) * math.cos(9.0 * u)
def camera(t):
    u = t / T_END
    return 32 - 3 * u, 6.75 - 0.45 * u, -5 + 10 * ss(u)

# the payoff: once every pin is its own block, two rings ripple out through the picture
RIPPLE_V, RIPPLE_W, RIPPLE_A = 1.5, 0.20, 0.34
def ripple_starts():
    tf = step_start(len(LEVELS) - 1) + T_MOVE
    return [tf + 0.25]
