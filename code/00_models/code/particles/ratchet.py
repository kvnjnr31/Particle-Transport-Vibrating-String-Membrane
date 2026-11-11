"""
ratchet.py

Timing of one ratchet cycle on the string: the tension slope sweeps from a0
to a1 with the drive on, the drive fades out, the slope resets while the
drive is off, and the drive fades back in so the grains gather at the nodes.
The control cycle sweeps the slope up and back down with the drive always on.
"""


def cycle_functions(kind, a0, a1, rate, t0, t_fade=30.0, t_quiet=150.0, t_gather=300.0):
    """a(t), drive envelope(t) and the cycle length, starting at t0."""
    ts = abs(a1 - a0) / rate
    if kind == "control":
        period = 2 * ts

        def a(t):
            s = (t - t0) % period if t > t0 else 0.0
            return a0 + (a1 - a0) * (s / ts if s < ts else 2.0 - s / ts)
        return a, (lambda t: 1.0), period
    period = ts + 2 * t_fade + t_quiet + t_gather

    def a(t):
        s = (t - t0) % period if t > t0 else 0.0
        if s < ts:
            return a0 + (a1 - a0) * s / ts
        q = (s - ts - t_fade - 0.5 * t_quiet) / (0.4 * t_quiet)     # reset late in the quiet time
        return a1 + (a0 - a1) * min(max(q, 0.0), 1.0)

    def env(t):
        s = (t - t0) % period if t > t0 else 0.0
        if s < ts:
            return 1.0
        if s < ts + t_fade:
            return 1.0 - (s - ts) / t_fade
        if s < ts + t_fade + t_quiet:
            return 0.0
        return min((s - ts - t_fade - t_quiet) / t_fade, 1.0)
    return a, env, period
