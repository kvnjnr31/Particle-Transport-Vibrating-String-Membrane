"""
run_all.py

Runs the numbered stages in order, one script after the next, to rebuild
every figure, table and the movie of the paper and its supplement. Each
step is one call of a numbered script in <stage>/code/. Data go to
<stage>/output_data/ and figures to <stage>/output_figures/.

Run from the code/ folder:

    python run_all.py --list                  # every step, its command and what it feeds
    python run_all.py                         # everything (about two days on 2 cores)
    python run_all.py --stage 02 04           # only these stages
    python run_all.py --only 04_fig_mode11    # only these steps
    python run_all.py --figures               # only the figure and table steps, from saved data
    python run_all.py --skip-existing         # leave steps whose first output is already there
    python run_all.py --figures --collect ../../paper/submission/Figures
                                              # also copy the figures under their paper names

Deps: the packages in requirements.txt; FFmpeg on the PATH for the movie.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import time

CODE = pathlib.Path(__file__).resolve().parent

# 1050 / n, rounded: gather time of the matched-protocol mode scan (Supplementary Table S3)
GATHER = {5: 210, 7: 150, 9: 117, 11: 95, 13: 81, 15: 70, 19: 55}

# (step id, kind, command, first output, what it feeds). kind "sim" writes data;
# kind "fig" draws figures or tables from saved data (Figs. 1-2 and S1-S4 run their own short sweeps).
STEPS = [
    # ---- 00 models: regression checks and the Bessel check --------------------------------------------
    ("00_checks", "fig", "00_models/code/00_run_checks.py", None, "solvers, drives and grain model"),
    ("00_bessel", "fig", "00_models/code/01_bessel_check.py",
     "00_models/output_data/string_bessel_check.csv", "discretisation error quoted in the model section"),
    # ---- 01 drives on the string ----------------------------------------------------------------------
    ("01_fig_mode5", "fig", "01_string_drives/code/00_drive_comparison_figures.py --mode 5",
     "01_string_drives/output_figures/fig_drives_mode5.png", "Figs. 1-2"),
    ("01_fig_mode3", "fig", "01_string_drives/code/00_drive_comparison_figures.py --mode 3",
     "01_string_drives/output_figures/fig_drives_mode3.png", "Figs. S1-S2, Table S1"),
    ("01_fig_mode7", "fig", "01_string_drives/code/00_drive_comparison_figures.py --mode 7",
     "01_string_drives/output_figures/fig_drives_mode7.png", "Figs. S3-S4, Table S1"),
    ("01_membrane_table", "sim", "01_string_drives/code/01_membrane_table.py --mode 5 1",
     "01_string_drives/output_data/membrane_table_mode51.csv", "membrane runs (Table 2, stage 05)"),
    ("01_loop_string", "sim", "01_string_drives/code/02_drive_runs.py loop --mode 5",
     "01_string_drives/output_data/main_loop_string_mode5.npz", "Fig. 3, Tables 1-2"),
    ("01_loop_membrane", "sim", "01_string_drives/code/02_drive_runs.py loop --mode 5 1 --membrane",
     "01_string_drives/output_data/main_loop_membrane_mode51.json", "Table 2 (membrane column)"),
    ("01_checks", "sim", "01_string_drives/code/02_drive_runs.py checks --mode 5",
     "01_string_drives/output_data/main_checks_string_mode5.json", "loop bandwidth, calibration and pull-in in the text"),
    ("01_rates", "sim", "01_string_drives/code/02_drive_runs.py rates --mode 5",
     "01_string_drives/output_data/main_rates_string_mode5.csv", "Fig. 4, Table 3"),
    ("01_fig_loop_rate", "fig", "01_string_drives/code/03_drive_figures.py --mode 5",
     "01_string_drives/output_figures/fig_loop_mode5.png", "Figs. 3-4"),
    # ---- 02 grains on a fixed standing wave -----------------------------------------------------------
    ("02_sweep", "sim", "02_standing_wave_grains/code/00_acceleration_sweep.py",
     "02_standing_wave_grains/output_data/accel_sweep.npz", "Figs. 5, S9 (about 1 h on 2 cores)"),
    ("02_extra", "sim", "02_standing_wave_grains/code/01_acceleration_extra.py",
     "02_standing_wave_grains/output_data/accel_histograms_extra.npz", "Figs. 5, S9"),
    ("02_fig_density", "fig", "02_standing_wave_grains/code/02_density_figures.py",
     "02_standing_wave_grains/output_figures/Fig5.png", "Fig. 5"),
    ("02_fig_raw", "fig", "02_standing_wave_grains/code/02_density_figures.py --raw",
     "02_standing_wave_grains/output_figures/fig_accel_raw.png", "Fig. S9"),
    # ---- 03 grains on the string through one sweep ----------------------------------------------------
    ("03_grains_mode3", "sim", "03_string_grains/code/00_grains_mode3.py",
     "03_string_grains/output_data/string_grains.npz", "Fig. S5"),
    ("03_rates_mode3", "sim", "03_string_grains/code/01_grain_rate_scan_mode3.py",
     "03_string_grains/output_data/string_grain_rate_scan.csv", "Table S2"),
    ("03_fig_mode3", "fig", "03_string_grains/code/02_grain_figure_mode3.py",
     "03_string_grains/output_figures/fig_string_grains.png", "Fig. S5"),
    ("03_sweeps_mode5", "sim", "03_string_grains/code/03_grain_sweeps_mode5.py --mode 5 --a0 -0.13 --a1 0.13 --amplitude 0.029",
     "03_string_grains/output_data/grain_sweeps_mode5.csv", "Table 4"),
    # ---- 04 ratchet transport on the string ------------------------------------------------------------
    ("04_ratchet5_rising", "sim", "04_string_ratchet/code/00_ratchet_runs.py --mode 5 --a0 -0.13 --a1 0.13 --rate 8e-5 --cycles 4 "
     "--control-cycles 2 --grains 3000 --amplitude 0.029 --seed 0 --tag _g3k_fwd_s0",
     "04_string_ratchet/output_data/fig_ratchet_mode5_g3k_fwd_s0.npz", "Fig. 6A, C, D, Table 5"),
    ("04_ratchet5_falling", "sim", "04_string_ratchet/code/00_ratchet_runs.py --mode 5 --a0 0.13 --a1 -0.13 --rate 8e-5 --cycles 4 "
     "--control-cycles 0 --grains 3000 --amplitude 0.029 --seed 0 --tag _g3k_rev_s0",
     "04_string_ratchet/output_data/fig_ratchet_mode5_g3k_rev_s0.npz", "Fig. 6B, D, Table 5"),
] + [
    (f"04_ratchet11_{d}_s{s}", "sim",
     f"04_string_ratchet/code/00_ratchet_runs.py --mode 11 --a0 {a0} --a1 {a1} --rate 8.5e-5 --cycles 5 --grains 500 "
     f"--amplitude 0.014 --seed {s} --tag _{d}" + (f"_s{s}" if s else ""),
     f"04_string_ratchet/output_data/fig_ratchet_mode11_{d}" + (f"_s{s}" if s else "") + ".npz",
     "Figs. S6-S7 (seed 0); seeds 1-2 for the spread")
    for d, a0, a1 in (("forward", -0.064, 0.064), ("reverse", 0.064, -0.064)) for s in (0, 1, 2)
] + [
    ("04_fig_mode5", "fig", "04_string_ratchet/code/01_ratchet_figures.py --mode 5 --set _g3k",
     "04_string_ratchet/output_figures/fig_ratchet_conveyor_mode5_g3k.png", "Fig. 6, Table 5"),
    ("04_fig_mode11", "fig", "04_string_ratchet/code/01_ratchet_figures.py --mode 11 --names forward reverse",
     "04_string_ratchet/output_figures/fig_ratchet_conveyor_mode11.png", "Figs. S6-S7"),
] + [
    (f"04_modes_{n}", "sim", f"04_string_ratchet/code/02_mode_scan_runs.py --mode {n} --quiet 60 --gather {g} --tag _v2",
     f"04_string_ratchet/output_data/conveyor_hops_mode{n}_v2.csv", "Figs. 7, S8, Table S3")
    for n, g in GATHER.items()
] + [
    ("04_fig_band", "fig", "04_string_ratchet/code/03_mode_band_figure.py",
     "04_string_ratchet/output_figures/Fig7.png", "Fig. 7"),
    ("04_fig_modes", "fig", "04_string_ratchet/code/04_mode_scan_figure.py",
     "04_string_ratchet/output_figures/fig_conveyor_modes.png", "Fig. S8, Table S3"),
] + [
    # ---- 05 self-regulating conveyor on the membrane -------------------------------------------------
    (f"05_conveyor_d{d}", "sim", f"05_membrane_conveyor/code/00_conveyor_runs.py run --d {d} --tag _ret",
     f"05_membrane_conveyor/output_data/adjustable_conveyor_ret_d{d}.npz",
     "Figs. 8-10, Tables 6-7 (about 1-2 h each)")
    for d in (2, 4, 6, 8)
] + [
    (f"05_conveyor_d{d}_seed1", "sim", f"05_membrane_conveyor/code/00_conveyor_runs.py run --d {d} --tag _ret_s1 --seed 1",
     f"05_membrane_conveyor/output_data/adjustable_conveyor_ret_s1_d{d}.npz", "second random seed: noise check")
    for d in (6, 8)
] + [
    ("05_movie", "fig", "05_membrane_conveyor/code/00_conveyor_runs.py movie --d 6 --tag _ret --crf 32",
     "05_membrane_conveyor/output_figures/adjustable_conveyor_ret_d6.mp4", "Movie S1"),
    ("05_fig_snapshots", "fig", "05_membrane_conveyor/code/01_conveyor_snapshots.py --d 6 --cycle 30",
     "05_membrane_conveyor/output_figures/fig_conveyor_snapshots.png", "Fig. 8"),
    ("05_profile", "fig", "05_membrane_conveyor/code/02_transport_profile.py --d 8 6 4 --tag _ret",
     "05_membrane_conveyor/output_data/conveyor_transport_x_ret.csv", "Fig. 9-10 noise panel"),
    ("05_fit", "fig", "05_membrane_conveyor/code/03_fit_reduced_model.py --d 8 6 4 --tag _ret",
     "05_membrane_conveyor/output_data/conveyor_model_fit_ret.npz", "fitted v and D, Tables 6-7"),
    ("05_fig_model", "fig", "05_membrane_conveyor/code/04_reduced_model_figures.py",
     "05_membrane_conveyor/output_figures/Fig9.png", "Figs. 9-10, Tables 6-7"),
]

# paper name -> file written by the steps above (without extension)
PAPER = {
    "Fig1": "01_string_drives/output_figures/fig_drives_mode5",
    "Fig2": "01_string_drives/output_figures/fig_snapshots_mode5",
    "Fig3": "01_string_drives/output_figures/fig_loop_mode5",
    "Fig4": "01_string_drives/output_figures/fig_rate_mode5",
    "Fig5": "02_standing_wave_grains/output_figures/Fig5",
    "Fig6": "04_string_ratchet/output_figures/fig_ratchet_conveyor_mode5_g3k",
    "Fig7": "04_string_ratchet/output_figures/Fig7",
    "Fig8": "05_membrane_conveyor/output_figures/fig_conveyor_snapshots",
    "Fig9": "05_membrane_conveyor/output_figures/Fig9",
    "Fig10": "05_membrane_conveyor/output_figures/Fig10",
    "FigS1": "01_string_drives/output_figures/fig_drives_mode3",
    "FigS2": "01_string_drives/output_figures/fig_snapshots_mode3",
    "FigS3": "01_string_drives/output_figures/fig_drives_mode7",
    "FigS4": "01_string_drives/output_figures/fig_snapshots_mode7",
    "FigS5": "03_string_grains/output_figures/fig_string_grains",
    "FigS6": "04_string_ratchet/output_figures/fig_ratchet_conveyor_mode11",
    "FigS7": "04_string_ratchet/output_figures/fig_ratchet_mechanism_mode11",
    "FigS8": "04_string_ratchet/output_figures/fig_conveyor_modes",
    "FigS9": "02_standing_wave_grains/output_figures/fig_accel_raw",
}
MOVIE = ("05_membrane_conveyor/output_figures/adjustable_conveyor_ret_d6.mp4", "Movie_S1.mp4")


def collect(dest):
    """Copy every paper figure, and the movie if present, to dest under its paper name."""
    dest.mkdir(parents=True, exist_ok=True)
    for name, src in PAPER.items():
        for ext in ("png", "pdf"):
            f = CODE / f"{src}.{ext}"
            if f.exists():
                shutil.copyfile(f, dest / f"{name}.{ext}")
        print(f"[copy] {src}.png -> {dest / name}.png")
    if (CODE / MOVIE[0]).exists():
        shutil.copyfile(CODE / MOVIE[0], dest / MOVIE[1])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--list", action="store_true", help="print the steps and stop")
    p.add_argument("--stage", nargs="+", default=None, help="stage numbers to run, e.g. 02 04")
    p.add_argument("--only", nargs="+", default=None, help="step ids to run")
    p.add_argument("--figures", action="store_true", help="only the figure and table steps")
    p.add_argument("--skip-existing", action="store_true", help="skip steps whose first output exists")
    p.add_argument("--collect", default=None, help="folder to copy the paper figures into")
    args = p.parse_args()
    steps = [s for s in STEPS
             if (args.stage is None or s[0][:2] in args.stage)
             and (args.only is None or s[0] in args.only)
             and (not args.figures or s[1] == "fig")]
    if args.list:
        for sid, kind, cmd, out, note in steps:
            print(f"{sid:22s} {kind}  {note}\n{'':28s}python {cmd}" + (f"\n{'':28s}-> {out}" if out else "") + "\n")
        return
    for sid, kind, cmd, out, note in steps:
        if args.skip_existing and out and (CODE / out).exists():
            print(f"[skip] {sid}: {out} exists")
            continue
        print(f"[run ] {sid}: python {cmd}", flush=True)
        t0 = time.time()
        subprocess.run([sys.executable] + cmd.split(), cwd=CODE, check=True)
        print(f"[done] {sid} in {(time.time() - t0) / 60:.1f} min", flush=True)
    if args.collect:
        collect(pathlib.Path(args.collect).resolve())


if __name__ == "__main__":
    main()
