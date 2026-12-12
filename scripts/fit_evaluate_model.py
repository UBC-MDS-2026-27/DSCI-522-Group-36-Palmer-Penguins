# author: Eniola Oladimeji
# date: 2026-12-01
"""
Fits a k-NN classifier for each penguin species to predict sex,
tunes k with cross-validation, evaluates on the test set,
and saves the fitted models and a results table.
"""

import os
import pickle
import sys

import click
import pandas as pd
from sklearn.model_selection import StratifiedKFold

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.tune_knn import tune_knn

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.evaluate_model import evaluate_model


@click.command()
@click.option(
    "--train-data",
    type=str,
    required=True,
    help="Path to the training CSV (e.g. data/processed/penguins_train.csv).",
)
@click.option(
    "--test-data",
    type=str,
    required=True,
    help="Path to the test CSV (e.g. data/processed/penguins_test.csv).",
)
@click.option(
    "--model-to",
    type=str,
    required=True,
    help="Folder where the fitted models are saved as .pickle files (e.g. results/models).",
)
@click.option(
    "--results-to",
    type=str,
    required=True,
    help="Folder where the results table (.csv) is saved (e.g. results).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    help="Random seed for shuffling the cross-validation folds, so the folds (and the chosen k) are the same every run.",
)
def main(train_data, test_data, model_to, results_to, seed):
    """Fit and evaluate a k-NN model per species and save models and results."""
    os.makedirs(model_to, exist_ok=True)
    os.makedirs(results_to, exist_ok=True)

    train_df = pd.read_csv(train_data)
    test_df = pd.read_csv(test_data)

    features = ["flipper_length_mm", "bill_length_mm", "bill_depth_mm", "body_mass_g"]
    target = "sex"
    species_list = ["Adelie", "Chinstrap", "Gentoo"]

    # shuffle the rows before making the 5 folds, so the seed changes the folds
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)

    results = []
    for species in species_list:
        train_sp = train_df[train_df["species"] == species]
        test_sp = test_df[test_df["species"] == species]
        X_train, y_train = train_sp[features], train_sp[target]
        X_test, y_test = test_sp[features], test_sp[target]

        grid = tune_knn(X_train, y_train, k_values=range(1, 20, 2), cv=cv)

        # save the fitted model
        with open(os.path.join(model_to, f"knn_{species.lower()}.pickle"), "wb") as f:
            pickle.dump(grid, f)

        results.append(
            {
                "Species": species,
                "Best k": grid.best_params_["kneighborsclassifier__n_neighbors"],
                "CV Accuracy": round(grid.best_score_, 3),
                **evaluate_model(grid, X_test, y_test),
            }
        )

    pd.DataFrame(results).to_csv(
        os.path.join(results_to, "model_results.csv"), index=False
    )


if __name__ == "__main__":
    main()
