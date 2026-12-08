import numpy as np


def evaluate_model(model, X_test, y_test):
    """
    Evaluate a fitted classifier on a test set.

    Parameters
    ----------
    model : object
        A fitted classifier with a predict() method, such as a scikit-learn
        estimator or a GridSearchCV object.
    X_test : pandas.DataFrame or array-like
        The test features.
    y_test : pandas.Series or array-like
        The true labels, with one label for each row of X_test.

    Returns
    -------
    dict
        A dictionary with three keys:
        "Test Accuracy" (the share of correct predictions, rounded to 3 decimals),
        "Correct" (the number of correct predictions) and
        "Test size" (the number of test observations).

    Raises
    ------
    TypeError
        If the model has no predict() method.
    ValueError
        If the test set is empty, or X_test and y_test have different lengths.

    Examples
    --------
    >>> evaluate_model(fitted_knn, X_test, y_test)
    {'Test Accuracy': 0.9, 'Correct': 27, 'Test size': 30}
    """
    if not hasattr(model, "predict"):
        raise TypeError("model must have a predict() method.")
    if len(y_test) == 0:
        raise ValueError("The test set is empty, so accuracy is undefined.")
    if len(X_test) != len(y_test):
        raise ValueError(
            f"X_test has {len(X_test)} rows but y_test has {len(y_test)} labels."
        )

    y_pred = np.asarray(model.predict(X_test))
    correct = int((y_pred == np.asarray(y_test)).sum())
    return {
        "Test Accuracy": round(correct / len(y_test), 3),
        "Correct": correct,
        "Test size": len(y_test),
    }
