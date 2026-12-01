# author: Eniola Oladimeji
# date: 2026-12-01
"""
Fits a k-NN classifier for each penguin species to predict sex,
tunes k with cross-validation, evaluates on the test set,
and saves the fitted models and a results table.
"""

import os
import pickle

import click
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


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
    help="Random seed so cross-validation gives the same result every run.",
)
def main(train_data, test_data, model_to, results_to, seed):
    """Fit and evaluate a k-NN model per species and save models and results."""
    np.random.seed(seed)
    os.makedirs(model_to, exist_ok=True)
    os.makedirs(results_to, exist_ok=True)

    train_df = pd.read_csv(train_data)
    test_df = pd.read_csv(test_data)

    features = ["flipper_length_mm", "bill_length_mm", "bill_depth_mm", "body_mass_g"]
    target = "sex"
    species_list = ["Adelie", "Chinstrap", "Gentoo"]

    pipe = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        KNeighborsClassifier(),
    )
    param_grid = {"kneighborsclassifier__n_neighbors": range(1, 20, 2)}

    results = []
    for species in species_list:
        train_sp = train_df[train_df["species"] == species]
        test_sp = test_df[test_df["species"] == species]
        X_train, y_train = train_sp[features], train_sp[target]
        X_test, y_test = test_sp[features], test_sp[target]

        grid = GridSearchCV(pipe, param_grid=param_grid, cv=5, scoring="accuracy")
        grid.fit(X_train, y_train)

        # save the fitted model
        with open(os.path.join(model_to, f"knn_{species.lower()}.pickle"), "wb") as f:
            pickle.dump(grid, f)

        y_pred = grid.predict(X_test)
        results.append(
            {
                "Species": species,
                "Best k": grid.best_params_["kneighborsclassifier__n_neighbors"],
                "CV Accuracy": round(grid.best_score_, 3),
                "Test Accuracy": round(grid.score(X_test, y_test), 3),
                "Correct": int((y_pred == y_test).sum()),
                "Test size": len(y_test),
            }
        )

    pd.DataFrame(results).to_csv(
        os.path.join(results_to, "model_results.csv"), index=False
    )


if __name__ == "__main__":
    main()
