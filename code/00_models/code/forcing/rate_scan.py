"""
rate_scan.py

One run of the sweep-rate test: start in the steady state, sweep the slope
a0 -> a1 at a given rate, hold, and return the worst purity, node error and
energy deviation seen from the start of the sweep to the end of the hold.
Used by 01_string_drives/code/02_drive_runs.py (Fig. 4, Table 3).
"""
import numpy as np

from . import schedules
from .simulation import Simulation, make_drive, steady_state_energy


def one_run(model, mode, dt, a0, a1, rate, kind, t_spin, t_hold):
    sched = schedules.linear_ramp(a0, a1, t_spin, rate)
    duration = abs(a1 - a0) / rate
    sim = Simulation(model, make_drive(kind, model, mode, sched), sched, mode, dt=dt)
    sim.start_in_steady_state().run(t_spin + duration + t_hold)
    t, a = sim.series("t"), sim.series("a")
    sel = t >= t_spin
    w_res = model.resonance_table(mode)
    a_ref = np.linspace(min(a0, a1), max(a0, a1), 25)
    e_ref = np.array([steady_state_energy(model, x, w_res(x)) for x in a_ref])
    ratio = sim.series("energy") / np.interp(a, a_ref, e_ref)
    s = sim.summary(t_from=t_spin)
    pk = sim.series("peak")
    return dict(sweep_time=duration, ring_down_times=duration * model.beta / 2.0,
                min_purity=s["min_purity"], max_node_error=s["max_node_error"],
                max_energy_deviation=float(np.abs(ratio[sel] - 1.0).max()),
                final_energy_deviation=float(abs(ratio[-1] - 1.0)),
                peak_min=float(pk[sel].min() / pk[sel][0]), peak_max=float(pk[sel].max() / pk[sel][0]))
