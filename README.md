# Particle transport by means of a vibrating string and membrane under variable tension

| Path | Contents |
| --- | --- |
| [`code/`](code/) | Simulation and analysis code, regression checks, and tabular results |
| [`literature/`](literature/) | Supporting references, including the master's thesis |
| [`notebooks/`](notebooks/) | [Maxwell (1861) notebook](notebooks/maxwell_1861_updated.ipynb) |

## Setup

From the repository root, using Python 3.13:

```sh
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell
or `source .venv/bin/activate` on macOS or Linux. Then install the dependencies
and run the regression checks:

```sh
python -m pip install -r code/requirements.txt
cd code
python tests/run_checks.py
```

See the [reproduction guide](code/reproduce/README.md) for the commands to
generate simulation arrays, figures, and movies. Movie rendering requires
FFmpeg on the PATH.

To run the notebook in JupyterLab, install it with
`python -m pip install jupyterlab` in the same environment, then launch
`jupyter lab` from the repository root.
