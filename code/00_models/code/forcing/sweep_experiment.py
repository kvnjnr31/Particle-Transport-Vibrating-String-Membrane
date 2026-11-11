"""Shared driver for the tension-sweep experiments (string and membrane)."""
import time

import numpy as np

from . import schedules
from .simulation import Simulation, make_drive, steady_state_energy



def run_sweep(model, mode, a0, a1, rate, t_spin, t_hold, drives, dt, F0=1.0,
              shape=None, schedule_kind="linear", verbose=True, steady_start=False,
              drive_kwargs=None):
    """Settle on resonance at a0, sweep to a1, hold.  One run per drive.

    steady_start : begin in the computed steady state, so t_spin only needs
                   to be long enough to show a flat baseline
    drive_kwargs : {drive name: extra arguments for make_drive}
    """
    drive_kwargs = drive_kwargs or {}
    duration = abs(a1 - a0) / rate
    if schedule_kind == "linear":
        sched = schedules.linear_ramp(a0, a1, t_spin, rate)
    elif schedule_kind == "smooth":
        sched = schedules.smooth_ramp(a0, a1, t_spin, duration)
    elif schedule_kind == "constant-frequency-rate":
        sched = schedules.constant_frequency_rate(model, mode, a0, a1, t_spin, duration)
    else:
        raise ValueError(schedule_kind)
    t_end = t_spin + duration + t_hold

    sims = {}
    for kind in drives:
        t0 = time.time()
        drive = make_drive(kind, model, mode, sched, shape=shape, **drive_kwargs.get(kind, {}))
        sim = Simulation(model, drive, sched, mode, F0=F0, shape=shape, dt=dt)
        if steady_start:
            sim.start_in_steady_state()
        sim.run(t_end)
        sims[kind] = sim
        if verbose:
            s = sim.summary(t_from=t_spin)
            print(f"{kind:8s} final energy {s['final_energy']:10.1f}   min purity {s['min_purity']:.4f}   "
                  f"max node error {s['max_node_error']:.4f}   "
                  f"nodes lost in {100 * s['fraction_cycles_nodes_lost']:.0f}% of cycles   "
                  f"({time.time() - t0:.0f} s)")

    # steady-state energy a perfectly tracked sweep would have
    w_res = model.resonance_table(mode)
    a_ref = np.linspace(a0, a1, 25)
    e_ref = np.array([steady_state_energy(model, a, w_res(a), F0, shape) for a in a_ref])
    return dict(sims=sims, schedule=sched, t_spin=t_spin, t_end=t_end, a_ref=a_ref, e_ref=e_ref,
                a0=a0, a1=a1, mode=mode, model=model)


def save_results(res, name, folder):
    """Write the time series of every drive in a sweep result to folder/name.npz."""
    out = dict(a_ref=res["a_ref"], e_ref=res["e_ref"])
    for kind, sim in res["sims"].items():
        meas, exp = sim.node_tracks()
        out.update({f"{kind}_t": sim.series("t"), f"{kind}_a": sim.series("a"),
                    f"{kind}_energy": sim.series("energy"), f"{kind}_purity": sim.series("purity"),
                    f"{kind}_peak": sim.series("peak"), f"{kind}_gain": sim.series("gain"),
                    f"{kind}_peak_acceleration": sim.series("peak") * sim.series("w") ** 2,
                    f"{kind}_w": sim.series("w"),
                    f"{kind}_nodes": meas, f"{kind}_expected_nodes": exp})
    path = folder / f"{name}.npz"
    np.savez(path, **out)
    return path


def make_model(kind, beta, points=None, size=None):
    """String or membrane with the default grids used by the experiments."""
    from .string_model import TensionString
    from .membrane_model import TensionMembrane
    if kind == "string":
        return TensionString(N=points or 301, beta=beta), 3, 0.02, -0.18
    Lx, Ly = size or (10.0, 7.0)
    Nx, Ny = points or (81, 57)
    return TensionMembrane(Lx=Lx, Ly=Ly, Nx=Nx, Ny=Ny, beta=beta), (3, 1), 0.04, -0.15
