"""
membrane_table.py

Lookup table for one membrane mode: slope a, eigenvalue, resonant frequency,
steady-state peak response per unit forcing and the x positions of the
interior nodal lines. The membrane conveyor runs read the resonance from this
table instead of solving the eigenproblem at every step.
"""
import numpy as np

import paths
from .compensation import response


def table_path(mode):
    """Lookup table of a membrane mode, written by 01_string_drives/code/01_membrane_table.py."""
    return paths.data(paths.STRING_DRIVES) / f"membrane_table_mode{mode[0]}{mode[1]}.csv"


def make_table(model, mode, samples=401, a_max=None):
    a_max = 0.97 * model.a_limit if a_max is None else a_max
    a = np.linspace(-a_max, a_max, samples)
    shape = model.uniform_shape()
    rows = []
    for x in a:
        lam = model.eigenvalue(x, mode)
        nodes = model.mode_nodes(x, mode)
        xs = np.atleast_1d(nodes[0] if isinstance(nodes, tuple) else nodes)
        rows.append([x, lam, np.sqrt(lam - 0.5 * model.beta ** 2),
                     response(model, x, mode, shape, "peak"), *xs[: mode[0] - 1]])
    return np.array(rows)
