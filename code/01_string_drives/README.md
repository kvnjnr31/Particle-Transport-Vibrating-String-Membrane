# 01 String drives

A driven, damped string with tension `T(x) = a (x - L/2) + b`. Sweeping the slope `a` moves the nodes of a fixed mode. This stage compares the drives that try to keep the mode through the sweep: a fixed frequency, direct substitution, the phase-continuous lookup drive and the phase-locked loop. It also writes the lookup table of membrane mode (5, 1), which stage 05 needs.

Paper: Figs. 1-4, S1-S4; Tables 1-3, S1.

## Steps

Run from the `code/` folder, in this order.

| Script | Command | Writes | Paper |
| --- | --- | --- | --- |
| `00_drive_comparison_figures.py` | `--mode 5`, `--mode 3`, `--mode 7` (about 2 min each; runs its own sweep) | `output_figures/fig_drives_mode<n>`, `fig_snapshots_mode<n>` | Figs. 1-2, S1-S4; Table S1 (printed) |
| `01_membrane_table.py` | `--mode 5 1` | `output_data/membrane_table_mode51.csv` | used by Table 2 and stage 05 |
| `02_drive_runs.py` | `loop --mode 5` | `output_data/main_loop_string_mode5.{npz,json}` | Fig. 3; Tables 1-2 |
| | `loop --mode 5 1 --membrane` | `output_data/main_loop_membrane_mode51.json` | Table 2 (membrane column) |
| | `checks --mode 5` | `output_data/main_checks_string_mode5.json` | loop numbers in the text |
| | `rates --mode 5` | `output_data/main_rates_string_mode5.csv` | Fig. 4; Table 3 |
| `03_drive_figures.py` | `--mode 5` | `output_figures/fig_loop_mode5`, `fig_rate_mode5` | Figs. 3-4 |

```sh
python run_all.py --stage 01
```

## Tables

| Table | Numbers come from |
| --- | --- |
| 1, 2 | `output_data/main_loop_string_mode5.json`; membrane column of Table 2 from `main_loop_membrane_mode51.json` |
| 3 | `output_data/main_rates_string_mode5.csv` (rows with beta = 0.015) |
| S1 | printed by `00_drive_comparison_figures.py --mode 3` and `--mode 7` |
