"""
grain_setup.py

Command-line options and set-up shared by the grain runs on the string
(03_string_grains): build the model and surface, and settle the grains at
the starting slope.
"""
from forcing.sweep_experiment import make_model
from particles.surface import StringSurface, MembraneSurface
from particles.experiment import settle


GRAIN_DEFAULTS = dict(string=dict(n=400), membrane=dict(n=1500))


def add_grain_arguments(p):
    p.add_argument("--model", default="string", choices=["string", "membrane"])
    p.add_argument("--a0", type=float, default=-0.15)
    p.add_argument("--a1", type=float, default=0.0)
    p.add_argument("--beta", type=float, default=0.05)
    p.add_argument("--grains", type=int, default=None)
    p.add_argument("--amplitude", type=float, default=0.05)
    p.add_argument("--gamma", type=float, default=4.0, help="peak surface acceleration / g")
    p.add_argument("--restitution", type=float, default=0.4)
    p.add_argument("--roughness", type=float, default=0.3,
                   help="random sideways kick per impact, as a fraction of the impact speed")
    p.add_argument("--t-settle", type=float, default=1000.0)
    p.add_argument("--t-hold", type=float, default=500.0)
    p.add_argument("--seed", type=int, default=0)


def build(args, drive):
    """Model, surface and the settled state for the given arguments."""
    points = (201 if args.model == "string" else None)
    model, mode, dt, _ = make_model(args.model, args.beta, points=points)
    surface = StringSurface(model) if args.model == "string" else MembraneSurface(model)
    n = args.grains or GRAIN_DEFAULTS[args.model]["n"]
    return settle(model, surface, mode, args.a0, drive=drive, amplitude=args.amplitude,
                  gamma=args.gamma, n_grains=n, t_settle=args.t_settle, dt=dt, seed=args.seed,
                  grain_kwargs=dict(restitution=args.restitution, roughness=args.roughness))
