# author: Eniola Oladimeji
# date: 2026-12-01
"""
Creates exploratory figures and a summary table from the
penguins training data and saves them to the results folder.
"""

import os

import click
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


@click.command()
@click.option(
    "--train-data",
    type=str,
    required=True,
    help="Path to the training CSV (e.g. data/processed/penguins_train.csv).",
)
@click.option(
    "--results-to",
    type=str,
    required=True,
    help="Folder where figures (.png) and tables (.csv) are saved (e.g. results).",
)
def main(train_data, results_to):
    """Make EDA figures and a summary table from TRAIN_DATA and save them to RESULTS_TO."""
    os.makedirs(results_to, exist_ok=True)

    train_df = pd.read_csv(train_data)
    species_list = ["Adelie", "Chinstrap", "Gentoo"]
    sex_order = sorted(train_df["sex"].unique())

    # summary table: count and mean measurements by species and sex
    summary_table = (
        train_df.groupby(["species", "sex"])
        .agg(
            count=("body_mass_g", "size"),
            body_mass=("body_mass_g", "mean"),
            flipper_length=("flipper_length_mm", "mean"),
            bill_length=("bill_length_mm", "mean"),
            bill_depth=("bill_depth_mm", "mean"),
        )
        .round(1)
        .rename(
            columns={
                "count": "Count",
                "body_mass": "Body mass (g)",
                "flipper_length": "Flipper length (mm)",
                "bill_length": "Bill length (mm)",
                "bill_depth": "Bill depth (mm)",
            }
        )
    )
    summary_table.index.names = ["Species", "Sex"]
    summary_table.to_csv(os.path.join(results_to, "summary_table.csv"))

    # figure 1: body mass boxplot by species and sex
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.boxplot(
        data=train_df,
        x="species",
        y="body_mass_g",
        hue="sex",
        order=species_list,
        hue_order=sex_order,
        ax=ax,
    )
    ax.set_xlabel("Species")
    ax.set_ylabel("Body mass (g)")
    ax.legend(title="Sex")
    plt.tight_layout()
    fig.savefig(os.path.join(results_to, "mass_boxplot.png"), dpi=300)
    plt.close(fig)

    # figure 2: bill depth vs body mass scatter, one panel per species
    g = sns.relplot(
        data=train_df,
        x="body_mass_g",
        y="bill_depth_mm",
        hue="sex",
        col="species",
        col_order=species_list,
        hue_order=sex_order,
        height=3.2,
        aspect=0.9,
        alpha=0.7,
        facet_kws={"sharex": False, "sharey": False},
    )
    g.set_axis_labels("Body mass (g)", "Bill depth (mm)")
    g.set_titles("{col_name}")
    g.legend.set_title("Sex")
    g.savefig(os.path.join(results_to, "bill_depth_scatter.png"), dpi=300)
    plt.close("all")


if __name__ == "__main__":
    main()
