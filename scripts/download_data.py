# Author: Eniola Oladimeji
# Date: Dec-01-2026

"""
Downloads the Palmer penguins dataset from a URL and saves it as a CSV file.
"""

import os

import click
import pandas as pd


@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="URL of the raw Palmer penguins CSV file to download.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="File path where the downloaded CSV is saved (e.g. data/raw/penguins.csv).",
)
def main(url, write_to):
    """Download the penguins data from URL and save it to WRITE_TO."""
    output_dir = os.path.dirname(write_to)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    df_raw = pd.read_csv(url)
    df_raw.to_csv(write_to, index=False)


if __name__ == "__main__":
    main()
