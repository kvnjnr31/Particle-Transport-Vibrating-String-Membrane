# 05 Membrane conveyor

A self-regulating conveyor on mode (5, 1) of the membrane. A feeder drops grains onto the belt at a distance `d` from the offload slot. After every sweep the grains on the belt are counted, and the feeder switches on below the target count and off above it. A reduced model (drift `v`, spreading `D`, a valve and a hopper) reproduces the feed rate and the grain count of the simulation.

Paper: Figs. 8-10; Tables 6-7; Movie S1.

## Steps

Run from the `code/` folder, in this order. Stage 01 must have written `membrane_table_mode51.csv` first.

| Script | What it does | Writes | Paper |
| --- | --- | --- | --- |
| `00_conveyor_runs.py` | `run --d <d> --tag _ret` for d = 2, 4, 6, 8 (1-2 h each); `--tag _ret_s1 --seed 1` for d = 6, 8; `movie --d 6 --tag _ret --crf 32` | `output_data/adjustable_conveyor_ret*_d<d>.npz` and `_series.npz`; `output_figures/adjustable_conveyor_ret_d6.mp4` | Figs. 8-10; Movie S1 |
| `01_conveyor_snapshots.py` | Four top views of one cycle (`--d 6 --cycle 30`) | `output_figures/fig_conveyor_snapshots` | Fig. 8 |
| `02_transport_profile.py` | Drift and spreading along the belt (`--d 8 6 4 --tag _ret`) | `output_data/conveyor_transport_x_ret.csv` | text |
| `03_fit_reduced_model.py` | Fits one `v` and one `D` to the runs d = 8, 6, 4 | `output_data/conveyor_model_fit_ret.npz` | Tables 6-7 |
| `04_reduced_model_figures.py` | Model against simulation, offloaded share against d, seed check | `output_figures/Fig9`, `Fig10`, `fig_reduced_model_noise`; `output_data/reduced_model_summary.csv` | Figs. 9-10; Tables 6-7 |

```sh
python run_all.py --stage 05
```

The full `.npz` of a run holds every grain at every frame and stays local. The `_series.npz` file holds the feed rate, grain count and totals, which is all the reduced model needs. The snapshots, the transport profile and the movie need the full file.
