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
    return None