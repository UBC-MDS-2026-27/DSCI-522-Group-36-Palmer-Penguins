import pandas as pd
import pytest

from src.make_summary_table import make_summary_table


def toy_penguins():
    """A small data frame with two species and both sexes."""
    return pd.DataFrame(
        {
            "species": ["Adelie", "Adelie", "Adelie", "Gentoo"],
            "sex": ["female", "female", "male", "male"],
            "body_mass_g": [3000.0, 3400.0, 4000.0, 5500.0],
            "flipper_length_mm": [180.0, 190.0, 195.0, 220.0],
            "bill_length_mm": [37.0, 39.0, 40.0, 49.0],
            "bill_depth_mm": [17.0, 18.0, 19.0, 15.0],
        }
    )


# normal case 1: one row per species and sex, with the right counts
def test_counts_per_group():
    result = make_summary_table(toy_penguins())
    assert len(result) == 3
    assert result.loc[("Adelie", "female"), "Count"] == 2
    assert result.loc[("Gentoo", "male"), "Count"] == 1


# normal case 2: the means are correct and rounded to 1 decimal
def test_means_are_correct():
    result = make_summary_table(toy_penguins())
    assert result.loc[("Adelie", "female"), "Body mass (g)"] == 3200.0
    assert result.loc[("Adelie", "female"), "Flipper length (mm)"] == 185.0


# edge case: a single penguin still gives a table with one row
def test_single_penguin():
    result = make_summary_table(toy_penguins().iloc[[0]])
    assert len(result) == 1
    assert result.loc[("Adelie", "female"), "Count"] == 1


# error case: input that is not a data frame stops the function
def test_not_a_dataframe():
    with pytest.raises(TypeError):
        make_summary_table([1, 2, 3])


# error case: a missing column stops the function
def test_missing_column():
    with pytest.raises(ValueError):
        make_summary_table(toy_penguins().drop(columns="sex"))
