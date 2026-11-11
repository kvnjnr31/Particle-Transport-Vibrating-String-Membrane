"""
03_fit_reduced_model.py

Fits one drift v and one spreading rate D of the reduced model
(particles/conveyor_model.py) to the three conveyor runs d = 8, 6 and 4, by
a grid search on a score that compares the grain count and the offloaded
and returned totals. Prints the fit (Tables 6-7 use v = 3.0e-4 and
D = 6.3e-4) and draws the model against each run.

Run from the code/ folder:
    python 05_membrane_conveyor/code/03_fit_reduced_model.py --d 8 6 4 --tag _ret

INPUTS (output_data/):
  - adjustable_conveyor_ret_d<d>_series.npz
OUTPUTS (output_data/, output_figures/):
  - conveyor_model_fit_ret.npz              score on the (v, D) grid and the best pair
  - fig_conveyor_model_fit_ret.{png,pdf}    quick-look figure

Deps: numpy, matplotlib.
"""
import argparse
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "00_models" / "code"))
import paths                                                                # noqa: E402
from forcing.paperstyle import style                                     # noqa: E402
from particles.conveyor_model import L, load_run, run_model, score, summary  # noqa: E402

DATA, FIGURES = paths.outputs(__file__)          # output_data/ and output_figures/ of this stage


def figure(args, params, name):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    style()
    nd = len(args.d)
    height = 3.4 * nd + 0.7
    fig, axes = plt.subplots(nd, 2, figsize=(11, height), sharex=True,
                             gridspec_kw=dict(left=0.08, right=0.985, top=1 - 0.55 / height, bottom=0.8 / height, hspace=0.42, wspace=0.24))
    axes = np.atleast_2d(axes)
    for r, d in enumerate(args.d):
        z, t = load_run(d, args.tag)
        period = float(z["period"])
        v, D = params[d]
        m = run_model(z, v, D)
        a0, a1 = axes[r]
        a0.plot(t[::50] / period, z["feed_rate"][::50], color="k", linewidth=1.5, label="Simulation")
        a0.plot(m["t"] / period, m["F"], color="0.5", linewidth=1.6, linestyle=(0, (4, 3)), label="Model")
        a0.set_ylim(0, 1.15 * float(z["feed_max"])); a0.set_ylabel("feed rate")
        a0.set_title(f"{'ABCDEF'[2 * r]}: Feed Rate, d = {d:g}", fontsize=15)
        a1.plot(t[::500] / period, z["count"][::500], color="k", linewidth=1.5, label="Simulation")
        a1.plot(m["t"] / period, m["N"], color="0.5", linewidth=1.6, linestyle=(0, (4, 3)), label="Model")
        a1.axhline(float(z["target"]), color="0.75", linewidth=1.0, linestyle=":")
        a1.set_ylim(0, 1.3 * max(z["count"].max(), m["N"].max())); a1.set_ylabel("grains on the conveyor")
        a1.set_title(f"{'ABCDEF'[2 * r + 1]}: Grains on the Conveyor, d = {d:g}", fontsize=15)
        for a in (a0, a1):
            a.set_xlim(0, round(t[-1] / period))
        if r == 0:
            a1.legend(loc="lower right", fontsize=12, ncol=2)
    for a in axes[-1]:
        a.set_xlabel("time (cycles)")
    for ext in ("png", "pdf"):
        fig.savefig(FIGURES / f"{name}.{ext}")
    print("saved", FIGURES / f"{name}.png")


def fit(args):
    """One (v, D) for all runs, by grid search on the score (grain count, offloaded and returned totals)."""
    vs = np.geomspace(*args.v_range, args.grid)
    Ds = np.geomspace(*args.D_range, args.grid)
    runs = [load_run(d, args.tag) for d in args.d]
    err = np.zeros((len(vs), len(Ds)))
    for i, v in enumerate(vs):
        for j, D in enumerate(Ds):
            err[i, j] = np.mean([score(z, t, run_model(z, v, D, cells=100, dt=2.0)) for z, t in runs])
    i, j = np.unravel_index(np.argmin(err), err.shape)
    v, D = vs[i], Ds[j]
    print(f"best fit: v = {v:.2e}, D = {D:.2e}, mean score {err[i, j]:.3f} (Peclet number vL/D = {v * L / D:.1f})")
    print(f"score with the hop-rate estimate v = {args.v:.2e}, D = {args.D:.2e}: "
          f"{np.mean([score(z, t, run_model(z, args.v, args.D, cells=100, dt=2.0)) for z, t in runs]):.3f}")
    np.savez(DATA / f"conveyor_model_fit{args.tag}.npz", v=vs, D=Ds, misfit=err, best=np.array([v, D]))
    for d, (z, t) in zip(args.d, runs):
        summary(z, t, run_model(z, v, D), f"d = {d:g}, fitted")
    figure(args, {d: (v, D) for d in args.d}, f"fig_conveyor_model_fit{args.tag}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--d", type=float, nargs="+", default=[8.0, 6.0, 4.0])
    p.add_argument("--tag", default="_ret")
    p.add_argument("--v", type=float, default=3.2e-4, help="drift (default: from the hop-rate estimate)")
    p.add_argument("--D", type=float, default=4.8e-4, help="spreading (default: from the hop-rate estimate)")
    p.add_argument("--v-range", type=float, nargs=2, default=[1.5e-4, 1.2e-3])
    p.add_argument("--D-range", type=float, nargs=2, default=[1e-4, 4e-3])
    p.add_argument("--grid", type=int, default=13)
    args = p.parse_args(argv)
    fit(args)


if __name__ == "__main__":
    main()
