# 03 String grains

Grains on the string while the tension slope sweeps the nodes along. The grains gather at the nodes and follow them when the sweep is slow enough. Mode 3 gives the supplementary figure and table; mode 5 gives Table 4.

Paper: Fig. S5; Tables 4, S2.

## Steps

Run from the `code/` folder, in this order.

| Script | What it does | Writes | Paper |
| --- | --- | --- | --- |
| `00_grains_mode3.py` | 400 grains through one sweep, mode 3 | `output_data/string_grains.npz` | Fig. S5 |
| `01_grain_rate_scan_mode3.py` | Grains against the sweep rate, mode 3 | `output_data/string_grain_rate_scan.csv` | Table S2 |
| `02_grain_figure_mode3.py` | Draws the mode-3 figure | `output_figures/fig_string_grains` | Fig. S5 |
| `03_grain_sweeps_mode5.py` | One sweep at several rates, mode 5 (`--mode 5 --a0 -0.13 --a1 0.13 --amplitude 0.029`) | `output_data/grain_sweeps_mode5.csv` | Table 4 |

```sh
python run_all.py --stage 03
```

The first two scripts also save a quick-look `.png` in `output_figures/`.
