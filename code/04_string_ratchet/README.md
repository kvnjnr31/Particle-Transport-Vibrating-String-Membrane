# 04 String ratchet

Ratchet transport on the string. Each cycle sweeps the tension slope with the drive on, so the grains follow the nodes. The drive then switches off, the slope resets, and the drive switches on again. The grains rest during the reset and slide on to the next node when the drive returns. The stage covers mode 5 (3000 grains), mode 11 (three seeds each way) and the transport speed of modes 5 to 19.

Paper: Figs. 6, 7, S6-S8; Tables 5, S3.

## Steps

Run from the `code/` folder, in this order. `run_all.py` holds the full commands.

| Script | What it does | Writes | Paper |
| --- | --- | --- | --- |
| `00_ratchet_runs.py` | Ratchet runs: mode 5 with the slope rising (plus the control) and falling; mode 11 forward and reverse, seeds 0-2 | `output_data/fig_ratchet_mode<n><tag>.npz` | Figs. 6, S6-S7 |
| `01_ratchet_figures.py` | `--mode 5 --set _g3k`; `--mode 11 --names forward reverse` | `output_figures/fig_ratchet_conveyor_mode5_g3k`, `fig_ratchet_conveyor_mode11`, `fig_ratchet_mechanism_mode11`; `output_data/ratchet_summary_mode5_g3k.csv` | Figs. 6, S6-S7; Table 5 |
| `02_mode_scan_runs.py` | Transport speed at 18 sweep rates, one run per mode 5, 7, 9, 11, 13, 15, 19 | `output_data/conveyor_hops_mode<n>_v2.{csv,npz}` | Figs. 7, S8; Table S3 |
| `03_mode_band_figure.py` | Mean over modes with a band from lowest to highest | `output_figures/Fig7`; `output_data/conveyor_band.csv` | Fig. 7 |
| `04_mode_scan_figure.py` | Each mode on its own, and peak speed against mode number | `output_figures/fig_conveyor_modes`; `output_data/conveyor_modes_summary.csv` | Fig. S8; Table S3 |

```sh
python run_all.py --stage 04
```

The gather time of the mode scan is `1050 / n`, rounded (210 for mode 5 down to 55 for mode 19).
