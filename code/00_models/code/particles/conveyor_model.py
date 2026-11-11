"""
conveyor_model.py

Reduced (continuum) model of the self-regulating membrane conveyor, and the
helpers that compare it with a grain simulation of the conveyor.

The model (feeder at x_f = L - d, belt 0 < x < L):

    valve      dF/dt = G,   dG/dt = (F_max u - F - 2 tau_f G) / tau_f^2
    belt       dn/dt = -v dn/dx + D d2n/dx2 + F(t) s(x)       s: the feeder box, unit area
               n(0) = 0 (return slot),  n(L) = 0 (offload slot)
    ends       B = D dn/dx at x = 0 (returned),  Q = -D dn/dx at x = L (offloaded)
    hopper     dR/dt = B - F H(R),  fresh supply S = F (1 - H(R))
    switch     at the end of each sweep: u = 1 if N = int n dx < N_target, else 0

The belt equation is solved with finite volumes (upwind drift, central
spreading, exact zero-density ends).  The switching times, the valve and the
feeder box are taken from the simulation run being compared.
"""
import numpy as np

import paths

L = 10.0


def solve(v, D, box, f_max, tau_f, target, period, t_sweep, t_end, cells=200, dt=1.0, n0=0.0, record=10.0):
    """Integrate the model.  Returns a dict of time series sampled every `record`."""
    dx = L / cells
    xc = (np.arange(cells) + 0.5) * dx
    src = ((xc + 0.5 * dx > box[0]) & (xc - 0.5 * dx < box[1])).astype(float)
    overlap = np.clip(np.minimum(xc + 0.5 * dx, box[1]) - np.maximum(xc - 0.5 * dx, box[0]), 0.0, None)
    src = overlap / overlap.sum() / dx                         # unit area, spread over the feeder box
    dt = min(dt, 0.4 * dx * dx / D, 0.5 * dx / max(v, 1e-12))
    n = np.full(cells, n0 / L)
    F = G = R = 0.0
    u = 1.0
    out = dict(t=[], F=[], N=[], R=[], B=[], Q=[], S=[], u=[])
    cum = dict(B=0.0, Q=0.0, S=0.0)
    steps = int(round(t_end / dt))
    rec_n = max(1, int(round(record / dt)))
    next_switch = t_sweep
    for i in range(steps):
        t = i * dt
        if t >= next_switch:
            u = 1.0 if n.sum() * dx < target else 0.0
            next_switch += period
        # valve
        G += dt * (f_max * u - F - 2 * tau_f * G) / tau_f ** 2
        F = min(max(F + dt * G, 0.0), f_max)
        # belt: fluxes at cell faces, J = v n_upwind - D dn/dx; zero density beyond both ends
        ng = np.concatenate(([-n[0]], n, [-n[-1]]))            # ghost cells give n = 0 on the end faces
        upw = np.where(v >= 0, ng[:-1], ng[1:])
        upw[0] = 0.0 if v >= 0 else n[0]
        upw[-1] = n[-1] if v >= 0 else 0.0
        J = v * upw - D * (ng[1:] - ng[:-1]) / dx
        b, q = -J[0], J[-1]                                    # out through the left end, out through the right end
        n = n + dt * (-(J[1:] - J[:-1]) / dx + F * src)
        n = np.maximum(n, 0.0)
        hopper_on = R > 1e-9
        R = max(R + dt * (b - (F if hopper_on else 0.0)), 0.0)
        s_rate = 0.0 if hopper_on else F
        cum["B"] += b * dt; cum["Q"] += q * dt; cum["S"] += s_rate * dt
        if i % rec_n == 0:
            out["t"].append(t); out["F"].append(F); out["N"].append(n.sum() * dx); out["R"].append(R)
            out["B"].append(cum["B"]); out["Q"].append(cum["Q"]); out["S"].append(cum["S"]); out["u"].append(u)
    return {k: np.array(v_) for k, v_ in out.items()}


def load_run(d, tag):
    z = np.load(paths.data(paths.MEMBRANE_CONVEYOR) / f"adjustable_conveyor{tag}_d{d:g}_series.npz")
    dt = float(z["dt"])
    t = np.arange(len(z["feed_rate"])) * dt
    return z, t


def run_model(z, v, D, cells=200, dt=1.0):
    t_end = len(z["feed_rate"]) * float(z["dt"])
    return solve(v, D, z["box"], float(z["feed_max"]), float(z["valve_tau"]), float(z["target"]), float(z["period"]),
                 float(z["times"][0]), t_end, cells=cells, dt=dt)


def misfit(z, t, m):
    """RMS difference of the grain count, relative to the target, over the whole run."""
    sim = z["count"][::500].astype(float)
    ts = t[::500]
    mod = np.interp(ts, m["t"], m["N"])
    return np.sqrt(np.mean((sim - mod) ** 2)) / float(z["target"])


def score(z, t, m):
    """Fit target: grain-count misfit plus the errors in total offloaded and total returned, as shares of grains fed."""
    fed = float(len(z["fed"]))
    return (misfit(z, t, m) + abs(m["Q"][-1] - len(z["exits"])) / fed + abs(m["B"][-1] - len(z["returns"])) / fed)


def summary(z, t, m, label):
    period = float(z["period"])
    T = t[-1]
    half = t > T / 2
    sim = dict(feed=z["feed_rate"][half].mean(), N=z["count"][half].mean(),
               off=len(z["exits"]), ret=len(z["returns"]), fed=len(z["fed"]), fresh=int(len(z["fed"]) - z["fed_returned"].sum()))
    mh = m["t"] > T / 2
    mod = dict(feed=m["F"][mh].mean(), N=m["N"][mh].mean(), off=m["Q"][-1], ret=m["B"][-1], fed=np.trapezoid(m["F"], m["t"]), fresh=m["S"][-1])
    ons = lambda u: np.flatnonzero(np.diff(u) > 0.5)           # noqa: E731
    print(f"{label}: second-half feed rate sim {sim['feed']:.3f} model {mod['feed']:.3f}; grains sim {sim['N']:.0f} model {mod['N']:.0f}; "
          f"offloaded sim {sim['off']} model {mod['off']:.0f}; returned sim {sim['ret']} model {mod['ret']:.0f}; "
          f"fed sim {sim['fed']} model {mod['fed']:.0f}; feeder switched on sim {int((np.diff(z['command'].astype(int)) > 0).sum())} "
          f"model {len(ons(m['u']))} times; misfit {misfit(z, t, m):.3f}")
    return sim, mod
