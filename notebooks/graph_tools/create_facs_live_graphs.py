# Creates chapter 4 and 5 facs plot

from pathlib import Path

import numpy as np
import polars as pl
from matplotlib import pyplot as plt

from notebooks.graph_tools.calc_p_val import generate_p_val, extract_group
from notebooks.graph_tools.enums import TestType
from notebooks.graph_tools.plot_genotype_comparison import GtComparisonCfg, plot_genotype_comparison
from protocols.formating import Genotype


def create_live_facs_graph(fig: plt.Figure, input_file: Path, test: str):
    # FACS graphs

    axes = fig.subplots(1, 3)

    # Configs
    cells = ["cd45#", "cd4#", "cd8#", ]
    y_maxs_skin = [200000, 100000, 100000]
    y_maxs_adrenal = [1000000, 100000, 400000]
    ages = ["young", "middle", "old"]

    df = generate_p_val(TestType.Student_t, input_file)


    # Groups
    for cell, ax in zip(cells, axes):
        for i, (age) in enumerate(ages):
            group_he: np.ndarray = extract_group(Genotype.HE, df, [{"cells": cell, "age": age}])
            group_ko: np.ndarray = extract_group(Genotype.KO, df, [{"cells": cell, "age": age}])
            p_val: float = (
                df.filter((pl.col("cells") == cell) & (pl.col("age") == age))
                .select("raw_p_val")
                .item()
            )

            cfg = GtComparisonCfg(set_index=i, group_title=age[0].upper(), y_lim=-5000000)
            plot_genotype_comparison(group_he, group_ko, ax, cfg, p_val)

    for y_max_skin, y_max_adrenal, ax in zip(y_maxs_skin, y_maxs_adrenal, axes):
        if test == "skin":
            ax.autoscale(False)
            ax.set_ylim(-10000, y_max_skin+0.5)
            axes[0].set_ylabel("# cells per 1cm2 skin")
        elif test == "adrenal":
            ax.autoscale(False)
            ax.set_ylim(-40000, y_max_adrenal+0.5)
            axes[0].set_ylabel("# cells per gland")

    # Make y axis 10^5
    axes[0].ticklabel_format(axis='y', style='sci', scilimits=(5,5))
    axes[1].ticklabel_format(axis='y', style='sci', scilimits=(5,5))
    axes[2].ticklabel_format(axis='y', style='sci', scilimits=(5,5))


def create_of_parent_graph(df, axes, markers, y_maxes, ages):
    for ax, marker, y_max in zip(axes, markers, y_maxes):
        marker_df = df.filter(pl.col("marker") == marker)

        for set_idx, age in enumerate(ages):
            row = marker_df.filter(pl.col("age") == age)

            # Extract HE values (he1–he5)
            he_vals = (
                row.select(pl.col("^he.*$"))
                .to_numpy()
                .ravel()
            )
            he_vals = he_vals[~np.isnan(he_vals)]

            # Extract KO values (ko1–ko5)
            ko_vals = (
                row.select(pl.col("^ko.*$"))
                .to_numpy()
                .ravel()
            )
            ko_vals = ko_vals[~np.isnan(ko_vals)]

            p_val = row.select("raw_p_val").item()

            cfg = GtComparisonCfg(
                title=marker,
                set_index=set_idx,
                y_max=y_max,
                y_lim=0,
            )

            plot_genotype_comparison(
                he_vals,
                ko_vals,
                ax,
                cfg,
                p_val
            )

        ax.set_xticks([])
        ax.set_xlabel("")


    axes[0].set_ylabel("% of parent")

    print("OF parent panel ready!")