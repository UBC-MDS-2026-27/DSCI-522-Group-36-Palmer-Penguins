# Author: Eniola Oladimeji
# Date: Dec-01-2026

"""
Cleans the raw Palmer penguins dataset and splits it into training and test set.

The raw data is validated with pandera right after it is read, and the training
data is validated again after the split. If a check fails, the script stops with
an error, except for the feature-feature correlation check, which only warns.
"""

import os

import click
import numpy as np
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

FEATURES = ["flipper_length_mm", "bill_length_mm", "bill_depth_mm", "body_mass_g"]
TARGET = "sex"
SPECIES_LIST = ["Adelie", "Chinstrap", "Gentoo"]
SEX_LEVELS = ["female", "male"]

MAX_MISSING = 0.10  # at most 10% missing values in any column we use
MIN_CLASS_SHARE = 0.40  # each sex is at least 40% of the observations with a sex
MAX_CORRELATION = 0.90  # absolute correlation above this is anomalous


def is_text(series):
    """Return True if the column holds text."""
    return pd.api.types.is_string_dtype(series)


def missing_below_threshold(series):
    """Return True if the share of missing values is at most MAX_MISSING."""
    return series.isna().mean() <= MAX_MISSING


def has_all_levels(levels):
    """Return a check that every level appears at least once in the column."""
    return lambda series: set(series.dropna().unique()) == set(levels)


def numeric_column(low, high):
    """Make a schema column for a number between low and high that may be missing."""
    return pa.Column(
        float,
        checks=[
            pa.Check.in_range(low, high, error=f"value outside {low}-{high}"),
            pa.Check(
                missing_below_threshold,
                ignore_na=False,
                error=f"more than {MAX_MISSING:.0%} of values are missing",
            ),
        ],
        nullable=True,
    )


def sex_shares_ok(df):
    """Return True if both sexes are present and neither is rarer than expected."""
    shares = df[TARGET].value_counts(normalize=True)
    return len(shares) == len(SEX_LEVELS) and shares.min() >= MIN_CLASS_SHARE


def target_correlation_ok(df):
    """Return True if no feature is anomalously correlated with the target."""
    is_male = df[TARGET].eq("male").astype(int)
    correlations = df[FEATURES].corrwith(is_male).abs()
    return bool((correlations <= MAX_CORRELATION).all())


def feature_correlation_ok(df):
    """Return True if no two features are anomalously correlated."""
    correlations = df[FEATURES].corr().abs()
    pairs = correlations.to_numpy()[np.triu_indices_from(correlations, k=1)]
    return bool((pairs <= MAX_CORRELATION).all())


# checks on the raw data (run before any cleaning). A failed check raises an error.
raw_schema = pa.DataFrameSchema(
    # correct column names: every column we use must exist (extra columns are fine)
    # correct data types, missingness, value ranges and category levels
    columns={
        "species": pa.Column(
            checks=[
                pa.Check(is_text, error="species must be text"),
                pa.Check.isin(SPECIES_LIST),
                pa.Check(has_all_levels(SPECIES_LIST), error="a species is missing"),
            ],
            nullable=False,
        ),
        "sex": pa.Column(
            checks=[
                pa.Check(is_text, error="sex must be text"),
                pa.Check.isin(SEX_LEVELS),
                pa.Check(has_all_levels(SEX_LEVELS), error="a sex is missing"),
                pa.Check(
                    missing_below_threshold,
                    ignore_na=False,
                    error=f"more than {MAX_MISSING:.0%} of values are missing",
                ),
            ],
            nullable=True,
        ),
        "flipper_length_mm": numeric_column(150, 250),
        "bill_length_mm": numeric_column(25, 70),
        "bill_depth_mm": numeric_column(8, 25),
        "body_mass_g": numeric_column(2000, 7500),
    },
    checks=[
        # no empty observations: no row where every value is missing
        pa.Check(lambda df: ~df.isna().all(axis=1), error="empty row found"),
        # no duplicate observations
        pa.Check(lambda df: ~df.duplicated(), error="duplicate row found"),
        # target follows the expected distribution (roughly balanced)
        pa.Check(
            sex_shares_ok,
            error=f"each sex should be at least {MIN_CLASS_SHARE:.0%} of the penguins",
        ),
    ],
    strict=False,
)

# checks on the training data only (run after the split, so no test data leaks)
train_schema = pa.DataFrameSchema(
    checks=[
        # no anomalous correlations between the target and the features: stops
        pa.Check(
            target_correlation_ok,
            error=f"a feature has a correlation above {MAX_CORRELATION} with sex",
        ),
        # no anomalous correlations between the features: warns and continues
        pa.Check(
            feature_correlation_ok,
            raise_warning=True,
            error=f"two features have a correlation above {MAX_CORRELATION}",
        ),
    ],
    strict=False,
)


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
    """Validate and clean RAW_DATA, split it by species, and save train/test CSVs to DATA_TO."""
    # correct data file format: a .csv file that can be read
    if not raw_data.lower().endswith(".csv"):
        raise click.BadParameter(
            f"{raw_data} is not a .csv file.", param_hint="--raw-data"
        )
    try:
        df_raw = pd.read_csv(raw_data)
    except Exception as error:
        raise click.ClickException(f"Could not read {raw_data} as a CSV: {error}")

    # validate the raw data: lazy=True reports every failed check at once, and
    # the script stops with an error if any check fails
    raw_schema.validate(df_raw, lazy=True)

    # create the output folder if it doesn't exist
    os.makedirs(data_to, exist_ok=True)

    # keep only the columns used in the analysis and drop rows with missing values
    cols_needed = ["species", "sex"] + FEATURES
    df_clean = df_raw[cols_needed].dropna().reset_index(drop=True)

    # split each species into train (75%) and test (25%), keeping the
    # same male/female balance in both (stratify)
    train_frames, test_frames = [], []
    for sp in SPECIES_LIST:
        sub = df_clean[df_clean["species"] == sp]
        X_train, X_test, y_train, y_test = train_test_split(
            sub[FEATURES],
            sub[TARGET],
            test_size=0.25,
            stratify=sub[TARGET],
            random_state=seed,
        )
        train_frames.append(X_train.assign(sex=y_train, species=sp))
        test_frames.append(X_test.assign(sex=y_test, species=sp))

    train_df = pd.concat(train_frames, ignore_index=True)
    test_df = pd.concat(test_frames, ignore_index=True)

    # validate the training data only (correlation checks), before saving anything
    train_schema.validate(train_df)

    # save the train and test sets
    train_df.to_csv(os.path.join(data_to, "penguins_train.csv"), index=False)
    test_df.to_csv(os.path.join(data_to, "penguins_test.csv"), index=False)
    click.echo("Data validation passed. Train and test sets saved.")


if __name__ == "__main__":
    main()
