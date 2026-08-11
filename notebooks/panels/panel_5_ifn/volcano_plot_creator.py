

import re
from pathlib import Path

import polars as pl
import matplotlib.pyplot as plt
import numpy as np

from protocols.paths import ROOT


# Colors
no_sig_color = "#808080"
up_color = "#b2182b"
down_color = "#1a9850"
ifn_gene_color = "black" # circle


def create_volcano_plot(
        subfig,
        transcriptome_file: Path,
        gmt_file: Path,
        pathway: str,
):
    TYPE_I_LABEL_GENES: set[str] = {
        "Irf1",
        "Ifnar1",
        "Myd88",
        "Tlr7",
        "Tlr8",
    }

    TYPE_II_LABEL_GENES: set[str] = {
        "Klrk1",
        "Ccr2",
        "Slc11a1",
        "Irgm",
        "Cd274",
    }


    # ----------------------------
    # Load transcriptome data
    # ----------------------------
    df_raw = pl.read_csv(transcriptome_file, separator=";")

    # Assign colors based on significance + direction
    df_raw = (
        df_raw.with_columns(
            pl.when(
                (pl.col("fdr_p_val") <= 0.05) &
                (pl.col("fold_change") >= 2)
            )
            .then(pl.lit(up_color))

            .when(
                (pl.col("fdr_p_val") <= 0.05) &
                (pl.col("fold_change") <= -2)
            )
            .then(pl.lit(down_color))

            .otherwise(pl.lit(no_sig_color))
            .alias("color")
        )
    )

    # ----------------------------
    # Prepare volcano coordinates
    # ----------------------------
    df_volcano = (
        df_raw.select([
            pl.col("gene_symbol").alias("gene"),

            (pl.col("ko_avg_log2") - pl.col("he_avg_log2"))
            .alias("fc_log2"),

            pl.col("fdr_p_val")
              .cast(pl.Float64)
              .clip(lower_bound=1e-300, upper_bound=1.0)
              .log10()
              .mul(-1)
              .alias("neglog10_fdr"),

            pl.col("color")
        ])
    )

    # ----------------------------
    # Plot setup
    # ----------------------------
    ax = subfig.add_subplot(1, 1, 1)

    df_no_sig = df_volcano.filter(pl.col("color") == no_sig_color)
    df_up = df_volcano.filter(pl.col("color") == up_color)
    df_down = df_volcano.filter(pl.col("color") == down_color)

    # Non-significant genes
    ax.scatter(
        df_no_sig["fc_log2"].to_numpy(),
        df_no_sig["neglog10_fdr"].to_numpy(),
        c=no_sig_color,
        s=8,
        alpha=0.6,
        rasterized=True,
    )

    # Upregulated genes
    ax.scatter(
        df_up["fc_log2"].to_numpy(),
        df_up["neglog10_fdr"].to_numpy(),
        c=up_color,
        s=8,
        alpha=0.6,
        rasterized=True,
    )

    # Downregulated genes
    ax.scatter(
        df_down["fc_log2"].to_numpy(),
        df_down["neglog10_fdr"].to_numpy(),
        c=down_color,
        s=8,
        alpha=0.6,
        rasterized=True,
    )

    # ----------------------------
    # Load IFN gene set
    # ----------------------------
    ifn_pathways = pl.read_csv(gmt_file, separator="\t", has_header=False)

    row = ifn_pathways.filter(
        pl.col("column_1") == pathway
    )

    ifn_gene_set = (
        row
        .select(pl.all().exclude("column_1"))
        .row(0)
    )

    ifn_gene_set = [g.lower() for g in ifn_gene_set if g not in (None, "")]

    # ----------------------------
    # Highlight pathway genes, label only selected genes
    # ----------------------------
    pathway_gene_set: set[str] = {
        gene.lower()
        for gene in ifn_gene_set
    }

    pathway_lower = pathway.lower()

    if "type ii interferon" in pathway_lower:
        selected_label_genes = TYPE_II_LABEL_GENES
    elif "type i interferon" in pathway_lower:
        selected_label_genes = TYPE_I_LABEL_GENES
    else:
        selected_label_genes = set()

    selected_label_gene_set: set[str] = {
        gene.lower()
        for gene in selected_label_genes
    }

    df_sig = pl.concat([df_up, df_down])

    df_sig_pathway = df_sig.filter(
        pl.col("gene")
        .cast(pl.Utf8)
        .str.to_lowercase()
        .is_in(list(pathway_gene_set))
    )

    # Circle all significant genes from this GO pathway
    ax.scatter(
        df_sig_pathway["fc_log2"].to_numpy(),
        df_sig_pathway["neglog10_fdr"].to_numpy(),
        s=40,
        facecolors="none",
        edgecolors=ifn_gene_color,
        linewidths=1.2,
        zorder=5,
    )

    df_labels = df_sig_pathway.filter(
        pl.col("gene")
        .cast(pl.Utf8)
        .str.to_lowercase()
        .is_in(list(selected_label_gene_set))
    )

    # Label only selected, interpretable genes
    for row in df_labels.iter_rows(named=True):
        ax.text(
            row["fc_log2"],
            row["neglog10_fdr"],
            row["gene"],
            fontsize=7,
            ha="left" if row["fc_log2"] >= 0 else "right",
            va="bottom",
            zorder=6,
        )

    # ----------------------------
    # Axis formatting
    # ------------------------
    ax.set_xlim(-12, 12)

    ax.set_xlabel("Fold change (log2 scale)")
    ax.set_ylabel("-log10(FDR p-value)")

    title = re.sub(r"GO:\d+", "", pathway).strip()
    ax.set_title(title)

    # Fold change tick labels
    ticks = np.arange(-12, 13, 2)

    ax.set_xticks(ticks)

    ax.set_xticklabels(
        [f"{int(2**t) if t >= 0 else -int(2**(-t))}" for t in ticks]
    )