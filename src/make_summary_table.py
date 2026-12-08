import pandas as pd


def make_summary_table(df):
    """
    Count penguins and average their measurements by species and sex.

    Parameters
    ----------
    df : pandas.DataFrame
        Penguin data with the columns species, sex, body_mass_g,
        flipper_length_mm, bill_length_mm and bill_depth_mm.

    Returns
    -------
    pandas.DataFrame
        One row per species and sex, with the count and the mean of each
        measurement, rounded to 1 decimal place.

    Raises
    ------
    TypeError
        If df is not a pandas DataFrame.
    ValueError
        If df is empty or is missing a required column.
    """
        # check the input first, so a wrong input stops with a clear message
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame")
    required = [
        "species",
        "sex",
        "body_mass_g",
        "flipper_length_mm",
        "bill_length_mm",
        "bill_depth_mm",
    ]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"df is missing the columns: {missing}")
    if df.empty:
        raise ValueError("df has no rows")

    # count and mean measurements by species and sex (moved from scripts/eda.py)
    summary = (
        df.groupby(["species", "sex"])
        .agg(
            count=("body_mass_g", "size"),
            body_mass=("body_mass_g", "mean"),
            flipper_length=("flipper_length_mm", "mean"),
            bill_length=("bill_length_mm", "mean"),
            bill_depth=("bill_depth_mm", "mean"),
        )
        .round(1)
        .rename(
            columns={
                "count": "Count",
                "body_mass": "Body mass (g)",
                "flipper_length": "Flipper length (mm)",
                "bill_length": "Bill length (mm)",
                "bill_depth": "Bill depth (mm)",
            }
        )
    )
    summary.index.names = ["Species", "Sex"]
    return summary