import sys
from dataclasses import dataclass
from typing import Optional

import numpy as np

import matplotlib as mpl

mpl.rcParams["font.family"] = "Arial"

from notebooks.graph_tools.plot_age_binned_values import p_to_stars
from notebooks.graph_tools.utils import calc_sem_and_mean, create_sem
from protocols.formating import Colors



@dataclass
class GtComparisonCfg:
    set_index: Optional[int] = 0
    y_lim: Optional[float] = 0
    use_asterisk_in_pval: Optional[bool] = True
    y_max: Optional[float] = None
    title: Optional[str] = None
    x_lab: Optional[str] = None
    y_lab: Optional[str] = None
    group_title: Optional[str] = None

def plot_genotype_comparison(y_he, y_ko, ax, cfg: GtComparisonCfg, p_val: float | None = None,):
    # Dynamically compute x positions for each set
    x_tick_he = 1 + 2 * cfg.set_index
    x_tick_ko = 2 + 2 * cfg.set_index
    p_val_location = (x_tick_he + x_tick_ko) / 2

    # Axis limits based on number of total sets
    ax.set_xlim(0.5, 2 * (cfg.set_index + 1) + 0.5)

    if y_he.size == 0 or y_ko.size == 0:
        sys.exit(f"plot_genotype_comparison failed while working with {cfg.title} because data is empty")

    x_he = np.random.normal(x_tick_he, 0.04, size=len(y_he))
    x_ko = np.random.normal(x_tick_ko, 0.04, size=len(y_ko))

    if cfg.y_max is None:
        y_max = max(y_he.max(), y_ko.max())  # dataset max y val
        ax.set_ylim(cfg.y_lim, y_max+0.5)  # y axis upper limit
    else:
        y_max = cfg.y_max
        ax.set_ylim(cfg.y_lim, y_max)

    ax.plot(x_he, y_he, 'o', color=Colors.BLUE.value, alpha=0.8, markersize=4)  # dark blue
    ax.plot(x_ko, y_ko, 'o', color=Colors.RED.value, alpha=0.8, markersize=4)  # dark red

    # Add title or subtitles under the x axis
    #ax.set_title(cfg.title, fontsize=8, fontweight='bold', fontstyle='italic')
    ax.set_title(cfg.title, fontsize=10, fontweight='bold')

    ax.set_xlabel(cfg.x_lab)
    ax.set_ylabel(cfg.y_lab)

    # Set subtitles around multiple groups in same graph
    if cfg.group_title is not None:
        ax.text(
            p_val_location,  # center between HE and KO
            -0.05,  # below the x-axis
            cfg.group_title,
            transform=ax.get_xaxis_transform(),
            ha='center',
            va='top'
        )

    #ax.tick_params(axis='x', labelbottom=False, labelsize=2)
    ax.tick_params(axis='y', labelsize=8)

    ax.set_xticks([])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Find SEM
    he_sem, he_mean = calc_sem_and_mean(y_he)
    ko_sem, ko_mean = calc_sem_and_mean(y_ko)

    create_sem(Colors.BLUE.value, he_mean, he_sem, x_tick_he, ax)
    create_sem(Colors.RED.value, ko_mean, ko_sem, x_tick_ko, ax)

    # p val
    if p_val is not None:
        # draw the bar in axis coordinates

        data_max = max(y_he.max(), y_ko.max())  # Find biggest src value

        if not cfg.use_asterisk_in_pval:
            ax.text(p_val_location, data_max + 0.15, f"{p_val:.3f}", ha='center', va='bottom')

        else:
            if p_val > 0.05:
                return
            p_val_str: str = p_to_stars(p_val)
            ax.text(p_val_location, data_max + 0.15, p_val_str, ha='center', va='bottom')

        y_bar = data_max + 0.13
        ax.plot(
            [x_tick_he, x_tick_ko],
            [y_bar, y_bar],
            color='black',
            lw=1.5
        )