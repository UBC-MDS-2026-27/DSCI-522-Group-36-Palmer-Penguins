import os
import sys

import pandas as pd
import pytest
from sklearn.neighbors import KNeighborsClassifier

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.evaluate_model import evaluate_model


class FixedModel:
    """A fake model that always returns the same predictions."""

    def __init__(self, predictions):
        self.predictions = predictions

    def predict(self, X):
        return self.predictions


def test_evaluate_model_all_predictions_correct():
    """A model that gets every label right has accuracy 1.0."""
    y_test = pd.Series(["male", "female", "male", "female"])
    model = FixedModel(["male", "female", "male", "female"])
    result = evaluate_model(model, pd.DataFrame({"x": [1, 2, 3, 4]}), y_test)
    assert result == {"Test Accuracy": 1.0, "Correct": 4, "Test size": 4}


def test_evaluate_model_half_of_predictions_correct():
    """A model that gets half the labels right has accuracy 0.5."""
    y_test = pd.Series(["male", "female", "male", "female"])
    model = FixedModel(["male", "female", "female", "male"])
    result = evaluate_model(model, pd.DataFrame({"x": [1, 2, 3, 4]}), y_test)
    assert result == {"Test Accuracy": 0.5, "Correct": 2, "Test size": 4}


def test_evaluate_model_works_with_a_real_scikit_learn_model():
    """A fitted k-NN classifier on clearly separated data gets everything right."""
    X_train = pd.DataFrame({"x": [1.0, 1.1, 0.9, 10.0, 10.1, 9.9]})
    y_train = ["female", "female", "female", "male", "male", "male"]
    model = KNeighborsClassifier(n_neighbors=1).fit(X_train, y_train)
    X_test = pd.DataFrame({"x": [1.05, 10.05]})
    result = evaluate_model(model, X_test, pd.Series(["female", "male"]))
    assert result["Test Accuracy"] == 1.0
    assert result["Correct"] == 2


def test_evaluate_model_rounds_accuracy_to_three_decimals():
    """Edge case: 1 correct out of 3 gives 0.333, not 0.3333333."""
    y_test = pd.Series(["a", "b", "c"])
    model = FixedModel(["a", "c", "b"])
    result = evaluate_model(model, pd.DataFrame({"x": [1, 2, 3]}), y_test)
    assert result["Test Accuracy"] == 0.333


def test_evaluate_model_single_observation():
    """Edge case: a test set with one row works."""
    result = evaluate_model(FixedModel(["male"]), pd.DataFrame({"x": [1]}), ["male"])
    assert result == {"Test Accuracy": 1.0, "Correct": 1, "Test size": 1}


def test_evaluate_model_rejects_empty_test_set():
    """Error case: an empty test set stops with a ValueError."""
    with pytest.raises(ValueError, match="empty"):
        evaluate_model(
            FixedModel([]), pd.DataFrame({"x": []}), pd.Series([], dtype=str)
        )


def test_evaluate_model_rejects_length_mismatch():
    """Error case: X_test and y_test of different lengths stop with a ValueError."""
    with pytest.raises(ValueError, match="rows"):
        evaluate_model(FixedModel(["a"]), pd.DataFrame({"x": [1, 2]}), ["a"])


def test_evaluate_model_rejects_object_without_predict():
    """Error case: something that is not a model stops with a TypeError."""
    with pytest.raises(TypeError, match="predict"):
        evaluate_model("not a model", pd.DataFrame({"x": [1]}), ["a"])
