import sys
from matplotlib.figure import SubFigure, Figure
from matplotlib.axes import Axes

def create_vertical_label(ax, text, x, y):
    ax.text(
        x, y,             # (x, y) in axis fraction coordinates
        text,             # your text
        va='center', ha='right',
        rotation='vertical',
        rotation_mode='anchor',
        fontsize=12,
        transform=ax.transAxes,
    )

def create_bottom_label(element, text, x, y):
    if isinstance(element, Axes):
        element.text(
            x, y,
            text,
            ha='center', va='top',
            fontsize=12,
            transform=element.transAxes,
        )

    elif isinstance(element, (SubFigure, Figure)):
        element.text(
            x, y,  # (x, y) in subfigure-relative coordinates
            text,
            ha='center', va='top',
            fontsize=12
        )
    else:
        sys.exit(f"Unknown type: {type(element)}")