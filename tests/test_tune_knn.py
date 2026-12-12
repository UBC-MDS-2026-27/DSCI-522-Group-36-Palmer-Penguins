import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.tune_knn import tune_knn


@pytest.fixture
def small_data():
    """Forty penguins-like rows with two overlapping classes."""
    rng = np.random.default_rng(0)
    X = pd.DataFrame(
        {
            "a": np.concatenate([rng.normal(0, 1, 20), rng.normal(1.5, 1, 20)]),
            "b": np.concatenate([rng.normal(0, 1, 20), rng.normal(1.5, 1, 20)]),
        }
    )
    y = pd.Series(["female"] * 20 + ["male"] * 20)
    return X, y


def test_tune_knn_same_seed_gives_same_results(small_data):
    """The same seed gives the same folds, so identical cross-validation scores."""
    X, y = small_data
    first = tune_knn(X, y, k_values=[1, 3, 5], cv=5, seed=522)
    second = tune_knn(X, y, k_values=[1, 3, 5], cv=5, seed=522)
    assert list(first.cv_results_["mean_test_score"]) == list(
        second.cv_results_["mean_test_score"]
    )


def test_tune_knn_with_seed_returns_a_fitted_grid_search(small_data):
    """A seed still gives a fitted GridSearchCV with the usual attributes."""
    X, y = small_data
    grid = tune_knn(X, y, k_values=[1, 3, 5], cv=5, seed=1)
    assert grid.best_params_["kneighborsclassifier__n_neighbors"] in [1, 3, 5]
    assert 0 <= grid.best_score_ <= 1


def test_tune_knn_seed_zero_is_a_valid_seed(small_data):
    """Edge case: a seed of 0 is used as a seed, not treated as no seed."""
    X, y = small_data
    first = tune_knn(X, y, k_values=[1, 3], cv=5, seed=0)
    second = tune_knn(X, y, k_values=[1, 3], cv=5, seed=0)
    assert list(first.cv_results_["mean_test_score"]) == list(
        second.cv_results_["mean_test_score"]
    )


def test_tune_knn_without_seed_still_works(small_data):
    """Edge case: leaving the seed out keeps the original behaviour."""
    X, y = small_data
    grid = tune_knn(X, y, k_values=[1, 3], cv=5)
    assert hasattr(grid, "best_score_")


def test_tune_knn_rejects_a_text_seed(small_data):
    """Error case: a seed that is not an integer stops with a TypeError."""
    X, y = small_data
    with pytest.raises(TypeError, match="seed"):
        tune_knn(X, y, seed="abc")


def test_tune_knn_rejects_a_float_seed(small_data):
    """Error case: a float seed stops with a TypeError."""
    X, y = small_data
    with pytest.raises(TypeError, match="seed"):
        tune_knn(X, y, seed=1.5)


def test_tune_knn_rejects_a_boolean_seed(small_data):
    """Error case: True is not accepted as a seed."""
    X, y = small_data
    with pytest.raises(TypeError, match="seed"):
        tune_knn(X, y, seed=True)
