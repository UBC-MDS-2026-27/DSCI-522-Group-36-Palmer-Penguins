import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def tune_knn(X_train, y_train, k_values=range(1, 20, 2), cv=5, seed=None):
    """Choose the number of neighbours for a k-NN classifier by cross-validation.

    The model is a pipeline that imputes missing values with the median,
    standardizes the features, then fits k-nearest neighbours, so the
    preprocessing is learned from the training folds only.

    Parameters
    ----------
    X_train : pandas.DataFrame
        Training features (numeric columns).
    y_train : pandas.Series
        Training labels, with the same number of rows as X_train.
    k_values : iterable of int, optional
        Numbers of neighbours to try. Each must be a positive integer.
        Default: odd values from 1 to 19.
    cv : int, optional
        Number of cross-validation folds, at least 2. Default: 5.
    seed : int, optional
        Random seed for shuffling the rows before making the folds. The folds
        keep the class proportions (stratified). With a seed, the same seed
        always gives the same folds and a different seed gives different
        folds. Default: None, which uses the plain, unshuffled cv folds.

    Returns
    -------
    sklearn.model_selection.GridSearchCV
        The fitted grid search. The best number of neighbours is in
        best_params_["kneighborsclassifier__n_neighbors"], its mean
        cross-validation accuracy is in best_score_, and the refitted
        best model is used by predict() and score().

    Raises
    ------
    TypeError
        If X_train is not a pandas DataFrame, y_train is not a pandas Series,
        or seed is not an integer or None.
    ValueError
        If X_train and y_train have different numbers of rows, k_values is
        empty or contains a value that is not a positive integer, or cv is
        less than 2.
    """
    if not isinstance(X_train, pd.DataFrame):
        raise TypeError("X_train must be a pandas DataFrame.")
    if not isinstance(y_train, pd.Series):
        raise TypeError("y_train must be a pandas Series.")
    if len(X_train) != len(y_train):
        raise ValueError("X_train and y_train must have the same number of rows.")

    k_values = list(k_values)
    if len(k_values) == 0:
        raise ValueError("k_values must contain at least one value.")
    for k in k_values:
        if isinstance(k, bool) or not isinstance(k, int) or k < 1:
            raise ValueError(f"Each k must be a positive integer, got {k!r}.")

    if not isinstance(cv, int) or cv < 2:
        raise ValueError(f"cv must be an integer of at least 2, got {cv!r}.")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise TypeError(f"seed must be an integer or None, got {seed!r}.")

    pipe = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        KNeighborsClassifier(),
    )
    param_grid = {"kneighborsclassifier__n_neighbors": k_values}
    if seed is None:
        folds = cv
    else:
        folds = StratifiedKFold(n_splits=cv, shuffle=True, random_state=seed)
    grid = GridSearchCV(pipe, param_grid=param_grid, cv=folds, scoring="accuracy")
    grid.fit(X_train, y_train)
    return grid
