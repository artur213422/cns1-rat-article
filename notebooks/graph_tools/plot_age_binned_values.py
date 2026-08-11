from dataclasses import dataclass
from typing import Optional

import numpy as np
import polars as pl
from scipy import stats

from notebooks.graph_tools.utils import create_sem, calc_sem_and_mean
from protocols.formating import Colors


@dataclass
class AgePlotCfg:
    groups: list
    title: Optional[str] = None
    x_label: Optional[str] = None
    y_max: Optional[float] = None


def p_to_stars(p: float) -> str:
    if p >= 0.05:
        return ""
    elif p > 0.01:
        return "*"
    elif p > 0.001:
        return "**"
    elif p > 0.0001:
        return "***"
    else:
        return "****"


def plot_age_binned_values(ax, cfg, dataset, color: str = Colors.BLUE.value):
    x_means = []
    y_means = []

    # detect genotype
    gt = dataset["gt"][0] if "gt" in dataset.columns else None

    # store values per group for stats
    if not hasattr(ax, "_age_bin_stats"):
        ax._age_bin_stats = {}

    for i, group in enumerate(cfg.groups):
        min_age, max_age = map(int, group.split("-"))

        grouped_data = dataset.filter(
            (pl.col("age").floor() >= min_age) &
            (pl.col("age").floor() <= max_age)
        )

        if grouped_data.height == 0:
            continue

        y = grouped_data["value"].to_numpy()

        # ---------- STORE DATA FOR MW ----------
        if group not in ax._age_bin_stats:
            ax._age_bin_stats[group] = {}

        ax._age_bin_stats[group][gt] = y

        # if both groups available → compute MW
        if (
                "he" in ax._age_bin_stats[group] and
                "ko" in ax._age_bin_stats[group]
        ):
            he_vals = ax._age_bin_stats[group]["he"]
            ko_vals = ax._age_bin_stats[group]["ko"]

            stat, p = stats.mannwhitneyu(
                he_vals,
                ko_vals,
                alternative="two-sided",
                method="exact" if min(len(he_vals), len(ko_vals)) <= 8 else "asymptotic"
            )

            stars = p_to_stars(p)

            if stars:
                # determine y position safely
                data_max = max(he_vals.max(), ko_vals.max())

                # if user forced y_max → respect it
                y_top = cfg.y_max if cfg.y_max is not None else ax.get_ylim()[1]

                bar_height = data_max + (y_top * 0.02)
                text_height = bar_height + (y_top * 0.01)

                # draw stars
                ax.text(
                    i + 1,
                    text_height,
                    stars,
                    ha="center",
                    va="bottom",
                    fontsize=11,
                    zorder=11
                )

        # ---------- plotting ----------
        x_center = i + 1
        x = np.random.normal(x_center, 0.05, size=len(y))
        ax.plot(x, y, "o", alpha=0.8, color=color, markersize=4)

        sem, mean = calc_sem_and_mean(y)
        create_sem(color, mean, sem, x_center, ax)

        x_means.append(x_center)
        y_means.append(mean)


    ax.plot(x_means, y_means, color=color, lw=1.5, alpha=0.9, zorder=5)

    if cfg.y_max is not None:
        ax.set_ylim(-10, cfg.y_max)

    ax.set_xticks(range(1, len(cfg.groups) + 1))
    ax.set_xticklabels(cfg.groups)
    ax.set_xlabel(cfg.x_label)
    ax.set_title(cfg.title)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

