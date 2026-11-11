# Particle transport by means of a vibrating string and membrane under variable tension

Code to reproduce the figures, tables and movie of the paper by K. L. Joiner. The paper extends the author's Master's thesis, *Particle Transport by Means of a Vibrating Membrane under Variable Tension* (San Diego State University, 2013), included in [`thesis/`](thesis/Masters_Thesis.pdf).

| Path | Contents |
| --- | --- |
| [`code/`](code/) | Simulation and figure code, regression checks, and the data behind the tables |
| [`thesis/`](thesis/) | The 2013 Master's thesis |

## Setup

From the repository root, using Python 3.13:

```sh
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux. Then install the dependencies and run the regression checks:

```sh
python -m pip install -r code/requirements.txt
cd code
python 00_models/code/00_run_checks.py
```

## Reproducing the paper

The code is a numbered pipeline, from `00_models` to `05_membrane_conveyor`. The [code README](code/README.md) lists the stages, the paper figures and tables each one makes, and where each figure is written. From `code/`:

```sh
python run_all.py --list      # every step in order
python run_all.py             # every step (about two days on 2 cores)
```

Movie rendering requires FFmpeg on the PATH.
