# Code

Every figure, table and the movie of the paper and its supplement come from the numbered stages below. Run the stages in order, and the scripts inside each stage in the order of their numbers. Each stage holds `code/` (numbered scripts), `output_data/` (data and tables) and `output_figures/` (figures and the movie), and has its own README.

| Step | Folder | Purpose | Paper |
| --- | --- | --- | --- |
| 00 | [`00_models`](00_models/) | Shared solvers, drives and grain model; regression checks; Bessel check | model section |
| 01 | [`01_string_drives`](01_string_drives/) | Keep one mode of the string while the tension slope sweeps | Figs. 1-4, S1-S4; Tables 1-3, S1 |
| 02 | [`02_standing_wave_grains`](02_standing_wave_grains/) | Where grains settle on a fixed standing wave | Figs. 5, S9 |
| 03 | [`03_string_grains`](03_string_grains/) | Grains on the string through one tension sweep | Fig. S5; Tables 4, S2 |
| 04 | [`04_string_ratchet`](04_string_ratchet/) | Ratchet transport on the string, mode 5, mode 11 and modes 5-19 | Figs. 6, 7, S6-S8; Tables 5, S3 |
| 05 | [`05_membrane_conveyor`](05_membrane_conveyor/) | Self-regulating conveyor on the membrane and its reduced model | Figs. 8-10; Tables 6-7; Movie S1 |

## Start here

Set up the environment as in the [repository README](../README.md#setup). Then, from this folder:

```sh
python 00_models/code/00_run_checks.py     # about 30 s
python run_all.py --list                   # every step, its command and what it feeds
python run_all.py                          # every step in order (about two days on 2 cores)
```

`run_all.py` runs one numbered script after the next. Useful options:

```sh
python run_all.py --stage 02 04            # only these stages
python run_all.py --figures                # only the figure and table steps, from saved data
python run_all.py --skip-existing          # skip steps whose first output already exists
python run_all.py --figures --collect ../../paper/submission/Figures   # copy figures under their paper names
```

Every script also runs on its own. Each starts with a header that says what it does, how to call it, what it reads and what it writes. Every script takes `--help`.

## Where each paper figure is written

| Paper | File |
| --- | --- |
| Fig. 1, 2 | `01_string_drives/output_figures/fig_drives_mode5`, `fig_snapshots_mode5` |
| Fig. 3, 4 | `01_string_drives/output_figures/fig_loop_mode5`, `fig_rate_mode5` |
| Fig. 5 | `02_standing_wave_grains/output_figures/Fig5` |
| Fig. 6 | `04_string_ratchet/output_figures/fig_ratchet_conveyor_mode5_g3k` |
| Fig. 7 | `04_string_ratchet/output_figures/Fig7` |
| Fig. 8 | `05_membrane_conveyor/output_figures/fig_conveyor_snapshots` |
| Fig. 9, 10 | `05_membrane_conveyor/output_figures/Fig9`, `Fig10` |
| Fig. S1-S4 | `01_string_drives/output_figures/fig_drives_mode3`, `fig_snapshots_mode3`, `fig_drives_mode7`, `fig_snapshots_mode7` |
| Fig. S5 | `03_string_grains/output_figures/fig_string_grains` |
| Fig. S6, S7 | `04_string_ratchet/output_figures/fig_ratchet_conveyor_mode11`, `fig_ratchet_mechanism_mode11` |
| Fig. S8 | `04_string_ratchet/output_figures/fig_conveyor_modes` |
| Fig. S9 | `02_standing_wave_grains/output_figures/fig_accel_raw` |
| Movie S1 | `05_membrane_conveyor/output_figures/adjustable_conveyor_ret_d6.mp4` |

## Conventions

* Tension `T(x) = a (x - L/2) + b`, with `|a| < 2b/L`. The slope `a` is swept. `b = 1` and `L = 10`, as in the thesis.
* Units are the non-dimensional units of the thesis (unit density), except in `02_standing_wave_grains`, which uses SI units.
* Resonant frequencies and mode shapes come from the eigenmodes of the discrete operator that is integrated, so the drive sits on the resonance of the grid in use.
* Time stepping is fourth-order Runge-Kutta.
* Grain runs are seeded (`--seed`, default 0), so a rerun on the same machine gives the same data. Compiled (numba) code and other library versions can change the last digits of chaotic grain paths. The statistics in the paper do not depend on this.

## Version control

The small `.csv` and `.json` files in `output_data/` hold the numbers behind the tables and stay in the repository. The large `.npz` files, the figures and the movie stay local (see `../.gitignore`); the scripts rebuild them.

Tested with Python 3.13, numpy 2.5, scipy 1.18, matplotlib 3.11 and numba 0.68.
