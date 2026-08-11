import numpy as np
import polars as pl


def calc_sem_and_mean(dataset: np.ndarray) -> tuple[float, float]:
    dataset = np.asarray(dataset)

    n = dataset.size
    mean = dataset.mean()
    sd = dataset.std(ddof=1) # sample SD
    sem = sd / np.sqrt(n)

    return sem, mean

def create_sem(color: str, mean: float, sem: float, location: int, ax):
    ax.errorbar(
        location,
        mean,
        yerr=sem,
        fmt='none', # Centre line
        color=color,
        elinewidth=1,
        capthick=1,
        capsize=4,
        zorder=7,
    )
    ax.hlines(
        y=mean,
        xmin=location - 0.15,  # controls width
        xmax=location + 0.15,
        color=color,
        lw=1,  # controls thickness
        zorder=7,
    )

def extract_values(
    df: pl.DataFrame,
    filter_options: list[dict] | None = None,
    value_col: str = "value",
) -> np.ndarray:
    """
    Extract numeric values from a long-format DataFrame as a 1D NumPy array.

    Parameters
    ----------
    df : pl.DataFrame
        Input dataframe
    filter_options : list[dict] | None
        List of filtering conditions, e.g. [{"gt": "HE"}, {"age": "old"}]
    value_col : str
        Name of the numeric column to extract

    Returns
    -------
    np.ndarray
        1D array of numeric values with nulls removed
    """

    exprs: list[pl.Expr] = []

    if filter_options is not None:
        for filt in filter_options:
            for col, val in filt.items():
                exprs.append(pl.col(col) == val)

    filtered_df = df.filter(pl.all_horizontal(exprs)) if exprs else df

    return (
        filtered_df
        .select(pl.col(value_col).cast(pl.Float64, strict=False))
        .drop_nulls()
        .to_numpy()
        .ravel()
    )