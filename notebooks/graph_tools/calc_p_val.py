from scipy import stats
import numpy as np
from protocols.formating import Genotype
from pathlib import Path
import polars as pl
from notebooks.graph_tools.enums import TestType
from statsmodels.stats.multitest import multipletests

def generate_p_val(test_type: TestType, file: Path):
    df = pl.read_csv(file, separator=";")

    raw_p_vals: list[float] = []

    # Find raw p vals
    for row in df.iter_rows(named=True):
        row_df = pl.DataFrame([row])

        he_group: np.ndarray = extract_group(Genotype.HE, row_df)
        ko_group: np.ndarray = extract_group(Genotype.KO, row_df)

        raw_p_val = calculate_p_val(test_type, he_group, ko_group)
        raw_p_vals.append(raw_p_val)

    # Add new column
    df = df.with_columns(
        pl.Series(name="raw_p_val", values=raw_p_vals)
    )

    # Overwrite file
    df.write_csv(file, separator=";")
    return df

def apply_holm_bonferroni(file: Path) -> pl.DataFrame:
    df = pl.read_csv(file, separator=";")

    if "raw_p_val" not in df.columns:
        raise ValueError("Column 'raw_p_val' not found")

    # If no test column → global Holm
    if "test" not in df.columns:
        _, holm_vals, _, _ = multipletests(
            df["raw_p_val"].to_list(),
            alpha=0.05,
            method="holm"
        )
        df = df.with_columns(
            pl.Series("holm_p_val", holm_vals)
        )

    # If test column exists → Holm per test group
    else:
        dfs = []

        for test_value in df["test"].unique().to_list():
            sub_df = df.filter(pl.col("test") == test_value)

            _, holm_vals, _, _ = multipletests(
                sub_df["raw_p_val"].to_list(),
                alpha=0.05,
                method="holm"
            )

            sub_df = sub_df.with_columns(
                pl.Series("holm_p_val", holm_vals)
            )

            dfs.append(sub_df)

        df = pl.concat(dfs)

    # Preserve ;
    df.write_csv(file, separator=";")
    return df

def calculate_p_val(test_type: TestType, he_group: np.ndarray, ko_group: np.ndarray) -> float:
    if test_type == TestType.Welch:
        stat, p_val = stats.ttest_ind(
                    he_group,
                    ko_group,
                    equal_var=False
                )
        return p_val
    elif test_type == TestType.Mann_Whitney:
        stat, p_val = stats.mannwhitneyu(
            he_group,
            ko_group,
            alternative="two-sided",
            method="exact" if min(len(he_group), len(ko_group)) <= 8 else "asymptotic"
        )
        return p_val
    elif test_type == TestType.Student_t:
        stat, p_val = stats.ttest_ind(
            he_group,
            ko_group,
            equal_var=True,  # pooled variance
            alternative="two-sided"
        )
        return p_val

    else:
        raise ValueError("Unknown test type")

def extract_group(gt: Genotype, df: pl.DataFrame, filtering: list[dict] | None = None) -> np.ndarray:
    gt_group = ""
    if gt == Genotype.KO:
        gt_group = "ko"
    elif gt == Genotype.HE:
        gt_group = "he"

    exprs: list[pl.Expr] = []

    # Filter out data
    if filtering is not None:
        for filt in filtering:
            for col, val in filt.items():
                exprs.append(pl.col(col) == val)

    filtered_df = df.filter(pl.all_horizontal(exprs)) if exprs else df

    # Select all columns whose name contains gt_str
    gt_cols = [
        c for c in filtered_df.columns
        if gt_group.lower() in c.lower()
    ]

    if not gt_cols:
        raise ValueError(f"No columns found containing '{gt_group}'")

    # Convert to NumPy and flatten to 1D
    return (
        filtered_df
        .select(gt_cols)
        .to_numpy()
        .ravel()
        [~np.isnan(filtered_df.select(gt_cols).to_numpy().ravel())]
    )



