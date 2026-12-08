import pandas as pd
from sklearn.model_selection import train_test_split


def grouped_train_test_split(df, group_col, target_col, test_size=0.25, seed=None):
    """
    Split a data frame into training and test sets separately within each group.

    Each group (for example, each penguin species) is split on its own, and the
    split is stratified by the target so the class balance is the same in the
    training and test sets of every group.

    Parameters
    ----------
    df : pandas.DataFrame
        The data to split. Must contain `group_col` and `target_col`.
    group_col : str
        Name of the column that defines the groups (e.g. "species").
    target_col : str
        Name of the target column to stratify on (e.g. "sex").
    test_size : float, default 0.25
        Share of each group's rows that go to the test set. Must be between 0 and 1.
    seed : int, optional
        Random seed so the split is the same every run.

    Returns
    -------
    tuple of (pandas.DataFrame, pandas.DataFrame)
        The training set and the test set, each with all the columns of `df`.

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.
    ValueError
        If `group_col` or `target_col` is not a column of `df`,
        or if `test_size` is not between 0 and 1.

    Examples
    --------
    >>> train_df, test_df = grouped_train_test_split(
    ...     penguins, group_col="species", target_col="sex", seed=522
    ... )
    """
    # stop with a clear error if the input is wrong
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")
    for col in [group_col, target_col]:
        if col not in df.columns:
            raise ValueError(f"'{col}' is not a column of df.")
    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    # split each group on its own, stratified by the target
    train_frames, test_frames = [], []
    for _, group_df in df.groupby(group_col):
        group_train, group_test = train_test_split(
            group_df,
            test_size=test_size,
            stratify=group_df[target_col],
            random_state=seed,
        )
        train_frames.append(group_train)
        test_frames.append(group_test)

    train_df = pd.concat(train_frames, ignore_index=True)
    test_df = pd.concat(test_frames, ignore_index=True)
    return train_df, test_df
