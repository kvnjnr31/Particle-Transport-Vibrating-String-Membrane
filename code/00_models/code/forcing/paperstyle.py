"""
paperstyle.py

Matplotlib style of the paper figures: black, white and grey, no grid.
style() gives the plain style; pub_style() adds the full box, inward ticks
and bold labels of the author's earlier published figures.
"""
BLACK = "black"


def style():
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams.update({
        "font.size": 17, "axes.titlesize": 18, "axes.labelsize": 18, "legend.fontsize": 15,
        "xtick.labelsize": 16, "ytick.labelsize": 16,
        "axes.edgecolor": BLACK, "axes.labelcolor": BLACK, "text.color": BLACK,
        "xtick.color": BLACK, "ytick.color": BLACK, "axes.linewidth": 1.0,
        "axes.grid": False, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.titlelocation": "left",
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "lines.linewidth": 2.0, "legend.frameon": False, "pdf.fonttype": 42, "savefig.dpi": 200,
    })
    import matplotlib.pyplot as plt
    return plt


def pub_style():
    """Style of the author's published figures: Arial-type font, full box around each panel,
    inward ticks on all four sides, heavier axis lines, bold axis labels, plain centred panel titles."""
    plt = style()
    import matplotlib
    matplotlib.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
        "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans", "mathtext.it": "Liberation Sans:italic",
        "mathtext.bf": "Liberation Sans:bold",
        "axes.spines.top": True, "axes.spines.right": True, "axes.linewidth": 1.4,
        "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
        "xtick.major.size": 6, "ytick.major.size": 6, "xtick.major.width": 1.3, "ytick.major.width": 1.3,
        "xtick.minor.visible": False, "ytick.minor.visible": False,
        "axes.titleweight": "normal", "axes.titlelocation": "left", "axes.titlesize": 22,
        "axes.labelweight": "bold", "axes.labelsize": 22, "legend.frameon": False,
        "xtick.labelsize": 20, "ytick.labelsize": 20, "legend.fontsize": 18, "font.size": 20,
    })
    return plt
