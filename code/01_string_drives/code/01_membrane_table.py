"""
01_membrane_table.py

Writes the lookup table for one membrane mode before any membrane run.
Columns: slope a, eigenvalue, resonant frequency, steady-state peak response
per unit forcing (for the feed-forward gain) and the x positions of the
interior nodal lines. --check compares the eigenvalues with the closed-form
(Kummer function) solution at a few slopes.

The membrane conveyor runs in 05_membrane_conveyor read this table.

Run from the code/ folder:
    python 01_string_drives/code/01_membrane_table.py --mode 5 1
    python 01_string_drives/code/01_membrane_table.py --mode 5 1 --check

INPUTS:  none
OUTPUTS (output_data/):
  - membrane_table_mode<n><m>.csv

Deps: numpy, scipy; mpmath for --check.
"""
import argparse
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "00_models" / "code"))
from forcing.sweep_experiment import make_model                          # noqa: E402
from forcing.membrane_table import make_table, table_path                # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", type=int, nargs=2, default=[5, 1])
    p.add_argument("--beta", type=float, default=0.05)
    p.add_argument("--samples", type=int, default=401)
    p.add_argument("--check", action="store_true")
    args = p.parse_args(argv)
    model, _, _, _ = make_model("membrane", args.beta)
    mode = tuple(args.mode)
    tab = make_table(model, mode, args.samples)
    cols = ["a", "eigenvalue", "omega_res", "peak_response"] + [f"node_x{i + 1}" for i in range(tab.shape[1] - 4)]
    path = table_path(mode)
    with open(path, "w") as fh:
        fh.write(f"# mode ({mode[0]},{mode[1]}) grid {model.Nx}x{model.Ny} beta {model.beta}\n")
        fh.write(",".join(cols) + "\n")
        for r in tab:
            fh.write(",".join(f"{v:.10g}" for v in r) + "\n")
    print(f"saved {path}  ({len(tab)} slopes from {tab[0, 0]:+.3f} to {tab[-1, 0]:+.3f})")
    print(f"resonance: {tab[:, 2].min():.4f} to {tab[:, 2].max():.4f}")
    if args.check:
        from forcing.kummer import eigenvalue
        from forcing.membrane_model import TensionMembrane
        fine = TensionMembrane(Lx=model.Lx, Ly=model.Ly, Nx=641, Ny=449, beta=model.beta)
        print("    a     grid(run)   grid(fine)   Kummer     run-Kummer in linewidths")
        for x in (-0.18, -0.1, -0.05, 0.05, 0.1, 0.18):
            lg, lf = model.eigenvalue(x, mode), fine.eigenvalue(x, mode)
            lk = eigenvalue(x, mode, model.Lx, model.Ly, guess=lf)
            print(f"  {x:+.2f}  {lg:.6f}   {lf:.6f}   {lk:.6f}   "
                  f"{(np.sqrt(lg) - np.sqrt(lk)) / model.beta:+.4f}")


if __name__ == "__main__":
    main()
