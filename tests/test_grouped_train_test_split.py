import pandas as pd
import pytest

from src.grouped_train_test_split import grouped_train_test_split


# small made-up data set used by the tests:
# 2 groups (A and B), each with 8 rows: 4 "female" and 4 "male"
@pytest.fixture
def toy_df():
    return pd.DataFrame(
        {
            "id": range(16),
            "group": ["A"] * 8 + ["B"] * 8,
            "target": ["female", "male"] * 8,
            "x": range(16),
        }
    )


# ---- normal case 1: the sizes and columns are right ----
def test_split_sizes_and_columns(toy_df):
    train_df, test_df = grouped_train_test_split(
        toy_df, group_col="group", target_col="target", test_size=0.25, seed=1
    )
    # 25% of 8 rows = 2 test rows per group, so 4 test and 12 train in total
    assert len(test_df) == 4
    assert len(train_df) == 12
    assert (test_df["group"].value_counts() == 2).all()
    # every column of the input is kept
    assert list(train_df.columns) == list(toy_df.columns)
    assert list(test_df.columns) == list(toy_df.columns)


# ---- normal case 2: stratified, no overlap, and reproducible with a seed ----
def test_split_is_stratified_and_reproducible(toy_df):
    train_df, test_df = grouped_train_test_split(
        toy_df, group_col="group", target_col="target", seed=1
    )
    # each group's test set has 1 female and 1 male (same balance as the input)
    for _, group_test in test_df.groupby("group"):
        assert (group_test["target"].value_counts() == 1).all()
    # no row is in both train and test
    assert set(train_df["id"]).isdisjoint(set(test_df["id"]))
    # the same seed gives the same split
    train_again, test_again = grouped_train_test_split(
        toy_df, group_col="group", target_col="target", seed=1
    )
    pd.testing.assert_frame_equal(test_df, test_again)


# ---- edge case: only one group ----
def test_split_with_one_group(toy_df):
    one_group = toy_df[toy_df["group"] == "A"]
    train_df, test_df = grouped_train_test_split(
        one_group, group_col="group", target_col="target", seed=1
    )
    # all 8 rows are used: 6 train + 2 test
    assert len(train_df) == 6
    assert len(test_df) == 2


# ---- error cases: wrong input stops the function ----
def test_error_when_df_is_not_a_dataframe():
    with pytest.raises(TypeError):
        grouped_train_test_split([1, 2, 3], group_col="group", target_col="target")


def test_error_when_column_is_missing(toy_df):
    with pytest.raises(ValueError):
        grouped_train_test_split(toy_df, group_col="species", target_col="target")


def test_error_when_test_size_is_invalid(toy_df):
    with pytest.raises(ValueError):
        grouped_train_test_split(
            toy_df, group_col="group", target_col="target", test_size=1.5
        )
