"""
01_acceleration_extra.py

Extra runs for Figs. 5 and S9: rough grains rolling with mu_r = 0.05 and
0.002, at Gamma0 = 2, 4 and 6. 00_acceleration_sweep.py covers rough grains
held in contact and rolling with mu_r = 0.01. Same protocol and settings as
the sweep: 2000 grains, 1800 drive periods, mode 5 of a 1 m string at 20 Hz.

Run from the code/ folder:
    python 02_standing_wave_grains/code/01_acceleration_extra.py   # a few minutes on 2 cores

INPUTS:  none
OUTPUTS (output_data/):
  - accel_histograms_extra.npz   final grain positions x_rough_mu<mu>_g<Gamma0>

Deps: numpy, numba.
"""
import argparse
import os
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "00_models" / "code"))
import paths                                                                # noqa: E402
from standing_wave_grains import P, run                                     # noqa: E402

DATA, FIGURES = paths.outputs(__file__)          # output_data/ and output_figures/ of this stage
CASES = [("rough_mu0.05", 0.05), ("rough_mu0.002", 0.002)]
GAMMAS = (2.0, 4.0, 6.0)
ROUGH = 0.3


def job(arg):
    name, mu, G, N, cycles, groups = arg
    _, x = run(G, mu, True, N, cycles, P["steps"], P["L"], P["n_mode"], P["f"],
               P["e_n"], P["e_t"], P["stick"], ROUGH, groups, 1)
    return f"x_{name}_g{G:g}", x


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grains", type=int, default=2000)
    ap.add_argument("--cycles", type=int, default=1800)
    ap.add_argument("--groups", type=int, default=4)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    a = ap.parse_args()
    jobs = [(n, mu, G, a.grains, a.cycles, a.groups) for n, mu in CASES for G in GAMMAS]
    with Pool(a.workers) as pool:
        out = dict(pool.imap_unordered(job, jobs))
    for k in sorted(out):
        print(k, "share within 2 cm of a node:", round(float(np.mean(np.abs((out[k] * 100 + 10) % 20 - 10) < 2)), 3))
    np.savez(DATA / "accel_histograms_extra.npz", **out)
    print("saved", DATA / "accel_histograms_extra.npz")
