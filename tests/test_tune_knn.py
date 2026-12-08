import pandas as pd
import pytest
from sklearn.model_selection import GridSearchCV

from src.tune_knn import tune_knn


@pytest.fixture
def penguins():
    """10 females and 10 males whose measurements do not overlap."""
    females = pd.DataFrame(
        {
            "body_mass_g": [3000.0 + 10 * i for i in range(10)],
            "flipper_length_mm": [180.0 + i for i in range(10)],
        }
    )
    males = pd.DataFrame(
        {
            "body_mass_g": [5000.0 + 10 * i for i in range(10)],
            "flipper_length_mm": [220.0 + i for i in range(10)],
        }
    )
    X = pd.concat([females, males], ignore_index=True)
    y = pd.Series(["female"] * 10 + ["male"] * 10)
    return X, y


# normal cases
def test_returns_fitted_grid_search(penguins):
    X, y = penguins
    grid = tune_knn(X, y, k_values=[1, 3, 5], cv=5)
    assert isinstance(grid, GridSearchCV)
    assert grid.best_params_["kneighborsclassifier__n_neighbors"] in [1, 3, 5]


def test_separable_data_is_perfect(penguins):
    X, y = penguins
    grid = tune_knn(X, y, k_values=[1, 3, 5], cv=5)
    assert grid.best_score_ == 1.0
    assert list(grid.predict(X)) == list(y)


def test_pipeline_scales_features(penguins):
    X, y = penguins
    grid = tune_knn(X, y, k_values=[3], cv=5)
    steps = list(grid.best_estimator_.named_steps)
    assert steps == ["simpleimputer", "standardscaler", "kneighborsclassifier"]


# edge case
def test_single_k_value(penguins):
    X, y = penguins
    grid = tune_knn(X, y, k_values=[7], cv=5)
    assert grid.best_params_["kneighborsclassifier__n_neighbors"] == 7


# error cases
def test_x_not_dataframe(penguins):
    X, y = penguins
    with pytest.raises(TypeError):
        tune_knn(X.values.tolist(), y)


def test_length_mismatch(penguins):
    X, y = penguins
    with pytest.raises(ValueError, match="same number of rows"):
        tune_knn(X, y.iloc[:-1])


def test_bad_k_value(penguins):
    X, y = penguins
    with pytest.raises(ValueError, match="positive integer"):
        tune_knn(X, y, k_values=[0, 3])


def test_cv_too_small(penguins):
    X, y = penguins
    with pytest.raises(ValueError, match="cv"):
        tune_knn(X, y, cv=1)