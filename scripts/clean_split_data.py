# Author: Eniola Oladimeji
# Date: Dec-01-2026

"""
Cleans the raw Palmer penguins dataset and splits it into training and test set.
"""

import os

import click
import pandas as pd
from sklearn.model_selection import train_test_split


@click.command()
@click.option(
    "--raw-data",
    type=str,
    required=True,
    help="Path to the raw penguins CSV (e.g. data/raw/penguins.csv).",
)
@click.option(
    "--data-to",
    type=str,
    required=True,
    help="Folder where the cleaned train and test CSVs are saved (e.g. data/processed).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    help="Random seed for the train/test split, so results are the same every run.",
)
def main(raw_data, data_to, seed):
    """Clean RAW_DATA, split it by species, and save train/test CSVs to DATA_TO."""
    # create the output folder if it doesn't exist
    os.makedirs(data_to, exist_ok=True)

    # read the raw data
    df_raw = pd.read_csv(raw_data)

    # keep only the columns used in the analysis and drop rows with missing values
    cols_needed = [
        "species",
        "sex",
        "flipper_length_mm",
        "bill_length_mm",
        "bill_depth_mm",
        "body_mass_g",
    ]
    df_clean = df_raw[cols_needed].dropna().reset_index(drop=True)
    # split each species into train (75%) and test (25%), keeping the
    # same male/female balance in both (stratify)
    features = ["flipper_length_mm", "bill_length_mm", "bill_depth_mm", "body_mass_g"]
    target = "sex"
    species_list = ["Adelie", "Chinstrap", "Gentoo"]

    train_frames, test_frames = [], []
    for sp in species_list:
        sub = df_clean[df_clean["species"] == sp]
        X_train, X_test, y_train, y_test = train_test_split(
            sub[features],
            sub[target],
            test_size=0.25,
            stratify=sub[target],
            random_state=seed,
        )
        train_frames.append(X_train.assign(sex=y_train, species=sp))
        test_frames.append(X_test.assign(sex=y_test, species=sp))

    train_df = pd.concat(train_frames, ignore_index=True)
    test_df = pd.concat(test_frames, ignore_index=True)

    # save the train and test sets
    train_df.to_csv(os.path.join(data_to, "penguins_train.csv"), index=False)
    test_df.to_csv(os.path.join(data_to, "penguins_test.csv"), index=False)


if __name__ == "__main__":
    main()
