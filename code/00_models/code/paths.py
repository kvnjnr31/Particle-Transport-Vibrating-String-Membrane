"""
paths.py

Folder layout of the code. Each numbered stage (00_models, 01_string_drives,
...) holds a code/ folder, an output_data/ folder and an output_figures/
folder. Scripts call outputs(__file__) to get the two output folders of their
own stage, and data(stage) to read the data of an earlier stage.
"""
from pathlib import Path

CODE = Path(__file__).resolve().parents[2]

MODELS = "00_models"
STRING_DRIVES = "01_string_drives"
STANDING_WAVE = "02_standing_wave_grains"
STRING_GRAINS = "03_string_grains"
STRING_RATCHET = "04_string_ratchet"
MEMBRANE_CONVEYOR = "05_membrane_conveyor"


def data(stage):
    """output_data/ folder of a stage, created if missing."""
    path = CODE / stage / "output_data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def figures(stage):
    """output_figures/ folder of a stage, created if missing."""
    path = CODE / stage / "output_figures"
    path.mkdir(parents=True, exist_ok=True)
    return path


def outputs(script):
    """(output_data, output_figures) of the stage that holds this script."""
    stage = Path(script).resolve().parents[1].name
    return data(stage), figures(stage)
