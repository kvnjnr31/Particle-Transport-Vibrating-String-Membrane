# 02 Standing-wave grains

Grains on a fixed standing wave (mode 5, 20 Hz, L = 1 m, SI units). The question: where do grains end up, as a function of the antinode acceleration `Gamma0 = A w^2 / g` and of what a grain does while it touches the surface?

Paper: Figs. 5, S9.

## Steps

Run from the `code/` folder, in this order.

| Script | What it does | Writes | Paper |
| --- | --- | --- | --- |
| `00_acceleration_sweep.py` | Sweeps `Gamma0` from 0.6 to 6.0 for six contact rules (about 1 h on 2 cores; `--quick` for a short check) | `output_data/accel_sweep.{npz,csv}` | Figs. 5, S9 |
| `01_acceleration_extra.py` | Rough grains rolling with `mu_r = 0.05` and `0.002` at `Gamma0` = 2, 4, 6 | `output_data/accel_histograms_extra.npz` | Figs. 5, S9 |
| `02_density_figures.py` | Smoothed densities; `--raw` for the histograms | `output_figures/Fig5`, `fig_accel_raw`; `output_data/accel_density.csv`, `accel_raw.csv` | Figs. 5, S9 |

`code/standing_wave_grains.py` is a helper module, not a step. It holds the compiled grain model on the analytic mode shape and the shared settings `P`.

```sh
python run_all.py --stage 02
```

## Protocol

2000 grains start evenly spread along the string. Each run lasts 1800 drive periods (90 s), cut into six blocks of 300 periods. The first two blocks are dropped and the last four averaged. The standard error comes from four independent subgroups of 500 grains (grains do not interact).

| Case | In contact | Roughness |
| --- | --- | --- |
| `held` | grain stays where it landed | 0 |
| `mu0.05`, `mu0.01`, `mu0.002` | grain rolls, rolling resistance `mu_r` | 0 |
| `rough_held` | stays where it landed | 0.3 |
| `rough_mu0.01` | rolls, `mu_r = 0.01` | 0.3 |
