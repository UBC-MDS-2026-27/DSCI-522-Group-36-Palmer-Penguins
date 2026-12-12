# Palmer Penguins Sex Prediction from Measurements

**DSCI 522, Group 36**

## Authors

- Eniola Oladimeji
- Rachel Yan
- Lareina Lyu
- David Zhang

## Summary
This project asks: **can we predict a penguin's sex from its physical measurements (e.g., flipper length and bill length)?** The analysis uses the [Palmer Penguins](https://github.com/allisonhorst/palmerpenguins) dataset.

We trained a separate k-nearest neighbours model for each species and found that it predicted sex with high accuracy for all three species, well above the baseline of always guessing the more common sex.
This suggests that simple body measurements could be used as a quick first estimate of penguin sex in the field, although our test sets were small.

## Rendered Report

The full report is available [here](https://ubc-mds-2026-27.github.io/DSCI-522-Group-36-Palmer-Penguins/).

## How to Run the Analysis

### 1. Clone the repository

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Group-36-Palmer-Penguins.git
cd DSCI-522-Group-36-Palmer-Penguins
```
> **Important:** Do not skip step 2. Without an existing key file, Docker will automatically create an empty folder named `~/.ssh/id_ed25519.pub`, and SSH connections into the container will fail until you delete that folder and run `ssh-keygen -t ed25519`.

### 2. Create an SSH key (if you don't already have one)

You can check if you already have an Ed25519 key by running `ls ~/.ssh/id_ed25519.pub` in your terminal. If the file does not exist, create one by running the command below and pressing **Enter** at each question:
```bash
ssh-keygen -t ed25519
```

### 3. Download docker image 
Open Docker Desktop first, then, from the repository root, pull the pre-built analysis container image using
``` bash
docker compose pull
```

### 4. Run the whole analysis

From the repository root, run the entire pipeline with one command:

```bash
docker compose run --rm analysis-env make all
```

This runs `make` inside the container. It downloads the data, validates, cleans and splits it, makes the exploratory table and figures, fits and evaluates the k-nearest neighbours models, and renders the report. It also copies the rendered report to `docs/index.html`, which is the file GitHub Pages serves. The internet connection is only needed for the data download.

`make` only reruns the steps whose inputs have changed, so running `make all` a second time is fast. To see what the steps do, open the `Makefile`.

### 5. Start again from scratch

To delete everything the pipeline created (the downloaded and processed data, the figures, tables and models in `results/`, and the rendered report in `analysis/`), run:

```bash
docker compose run --rm analysis-env make clean
```

Then run `make all` again to rebuild everything. `make clean` keeps `docs/`, so the published report is not deleted.

### 6. View the rendered report

After `make all` has finished, the report is saved to `analysis/penguins-analysis.html` and `analysis/penguins-analysis.pdf`.

To open the rendered report, run the command for your operating system from the root of the repository. Run it in your normal terminal, not inside the container:

```bash
open analysis/penguins-analysis.html        # macOS
start analysis/penguins-analysis.html       # Windows (PowerShell or Command Prompt)
xdg-open analysis/penguins-analysis.html    # Linux
```

You can open the PDF the same way by replacing `.html` with `.pdf`, or double-click either file in your file browser.

### 7. How to stop the container 
Because the commands above use the `--rm` flag, the container stops and is removed automatically as soon as each command finishes. *(If you start the container in the background with `docker compose up -d`, run `docker compose down` to stop and remove it.)*

### 8. Running the Tests

The functions in `src/` are tested with `pytest`, and the tests are in the `tests/` folder. From the repository root, run:

```bash
docker compose run --rm analysis-env uv run python -m pytest
```

Use `python -m pytest` instead of plain `pytest`, because it lets the tests find the `src` folder.

## Contributing

Want to make changes to the project? Please see [CONTRIBUTING.md](CONTRIBUTING.md) for instructions on setting up your development environment and submitting changes.

## Dependencies

- [Docker](https://docker.com) (with Docker Compose) to run the containerized analysis environment
- Inside the container: [uv](https://docs.astral.sh/uv/), [Quarto](https://quarto.org/), Python, and the packages listed in `pyproject.toml` and `uv.lock`

## Licenses

- **Code:** MIT License
- **Report and written content:** CC BY-NC-ND 4.0

See [LICENSE.md](LICENSE.md) for the full text.

## AI Use Statement

We used generative AI (Claude) in this project to help with Git workflow questions, debug code, and draft documentation. All AI-generated content was reviewed and edited by team members, who take responsibility for the final work.
