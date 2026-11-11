# 00 Models

Shared code for every later stage: the string and membrane solvers with a tension gradient, the drives that keep a mode through a tension sweep, and the grain model. The stage also holds two checks to run first.

## Steps

| Script | What it does | Writes |
| --- | --- | --- |
| `code/00_run_checks.py` | Regression checks of the solvers, drives and grain model (about 30 s) | nothing; prints PASS or FAIL |
| `code/01_bessel_check.py` | Compares the Bessel modes of the thesis with the grid modes of the string; the paper quotes the gap for 301 points | `output_data/string_bessel_check.csv` |

```sh
python 00_models/code/00_run_checks.py
python 00_models/code/01_bessel_check.py
```

## Library (`code/`)

The numbered scripts of every stage add `00_models/code` to the Python path and import from here.

| | File | What it holds |
| --- | --- | --- |
| | `paths.py` | Stage folders: `outputs(__file__)` gives the `output_data/` and `output_figures/` of the calling stage |
| Models | `forcing/string_model.py` | `TensionString`: equation, discrete eigenmodes, resonance, energy, node finder |
| | `forcing/membrane_model.py` | `TensionMembrane`: the same for a rectangular membrane, modes labelled `(n, m)` |
| | `forcing/bessel.py` | Analytic Bessel modes of the string (thesis Ch. 2-3) |
| | `forcing/kummer.py` | Closed-form membrane modes, used to check the membrane lookup table |
| | `forcing/membrane_table.py` | Builds and locates the lookup table of a membrane mode |
| Drives | `forcing/drive.py` | `PLLDrive` (phase-locked loop), `TableDrive` (lookup drive), `Sensor` |
| | `forcing/compensation.py` | Feed-forward amplitude gain from the mode table |
| | `forcing/legacy_drives.py` | Fixed frequency, direct substitution and plain velocity feedback (the failing drives of Fig. 1) |
| | `forcing/schedules.py` | Tension schedules `a(t)` |
| Engine | `forcing/simulation.py` | `Simulation` (RK4 stepping, diagnostics once per drive cycle), `make_drive`, `steady_state_energy` |
| | `forcing/sweep_experiment.py` | Start / sweep / hold experiment and saving |
| | `forcing/rate_scan.py` | One run of the sweep-rate test (Fig. 4, Table 3) |
| | `forcing/paperstyle.py`, `forcing/plotstyle.py` | Figure styles: paper figures and quick-look figures |
| Grains | `particles/grains.py` | `Grains`: free flight, inelastic impact with the moving surface, resting contact |
| | `particles/fast_grains.py` | Compiled (numba) grain step on the string |
| | `particles/roll_grains.py` | Rough grains that roll in contact, on the membrane |
| | `particles/surface.py` | Height, velocity and slope of the surface at the grain positions |
| | `particles/experiment.py` | `settle`, `sweep` and the node statistics |
| | `particles/grain_setup.py` | Options and set-up shared by the grain runs of stage 03 |
| | `particles/ratchet.py` | Timing of one ratchet cycle (stage 04) |
| | `particles/conveyor_model.py` | Reduced model of the membrane conveyor (stage 05) |

Drive names used by `make_drive`:

| Name | Frequency from | Amplitude from |
| --- | --- | --- |
| `pll` | phase-locked loop | not controlled |
| `pll+agc` | phase-locked loop | its own amplitude loop (no table) |
| `pll+gain` | phase-locked loop | feed-forward gain (amplitude table) |
| `table` | resonance table (lookup drive) | not controlled |
| `table+gain` | resonance table | feed-forward gain |
| `fixed`, `naive`, `self` | `legacy_drives.py` | |

### Equations

String:

    u_tt = (T(x) u_x)_x - beta u_t + F0 shape(x) c(t)

Membrane (isotropic tension varying along x only):

    u_tt = d/dx(T(x) u_x) + T(x) u_yy - beta u_t + F0 shape(x, y) c(t)

with `T(x) = a (x - L/2) + b`. The membrane modes separate as
`phi(x) sin(m pi y / Ly)`, but `phi` solves
`-(T phi')' + T (m pi / Ly)^2 phi = lam phi`, which has an extra term
compared with the string. The membrane modes are therefore not products of
the string's Bessel modes (the thesis conclusions suggest they are).

### Diagnostics

Once per drive cycle the simulation demodulates the motion at the drive
phase to get the standing-wave shape, then records:

* **energy**, compared with the steady-state energy the target mode would
  have at the current tension (`steady_state_energy`, a modal sum);
* **purity**, the share of the oscillation that is the target mode (0 to 1);
* **nodes**, measured against the target mode's nodes;
* **peak**, the largest displacement anywhere on the surface.

The shape is an average over one cycle, so it is compared with the target
mode at that cycle's mean tension. Runs start in the computed steady state
(`Simulation.start_in_steady_state`), so no settling run is needed.

### The phase-locked loop

The force is `F0 * shape * gain * cos(phi)`. A sensor reads displacement and
velocity (here averaged over the surface), which gives the phase lag of the
response directly. The loop steers its frequency until that lag is 90
degrees, which is the resonance.

* **One tuning number,** `bandwidth` (default 0.1). The loop needs
  `bandwidth^2` well above the rate at which the resonance moves. At 0.02 it
  lagged by 0.44 linewidths and lost 16% of the energy mid-sweep; 0.07 to
  0.15 matched the baseline.
* **It has to be started near the resonance,** on a steady state. Closing
  the loop from a fixed-frequency steady state, it pulled in from 1% off
  (half a linewidth) at bandwidth 0.1, and from 3% and 10% off at bandwidth
  0.03. From 3% and 10% off at bandwidth 0.1 it ran away (only a few cases
  tried).
* **One calibration.** The other modes add a constant phase offset to the
  sensor signal. `calibrate=True` reads that offset once at the start, on
  resonance. Uncalibrated, the loop settles 0.10 linewidths off and 4.5%
  low in energy. The offset grows with damping: at `beta = 0.05` the loop
  ends the sweep 1.8% off in energy.

### The grain model

* Free flight under gravity between contacts.
* Impact: in the frame of the surface point, the normal velocity is reversed and multiplied by `restitution`. The tangential velocity is multiplied by `tangential_restitution`. A tilted surface kicks the grain sideways.
* `roughness`: each impact adds a random sideways velocity of size `roughness * impact speed`. This stands in for irregular grains and a rough surface.
* A grain that lands slowly stays on the surface, slides with a friction rate, and lifts off when the surface falls away faster than `g`. In `particles/roll_grains.py` the grain rolls instead, against a rolling resistance.
* Gravity is set from the peak surface acceleration in units of `g`. Around each node the local acceleration is below `g`, and a resting grain there cannot lift off.

Not in the model: grain-grain collisions, any force from the grains on the surface, exact impact times (contacts are resolved at the end of each time step), and in-plane motion of the surface.
