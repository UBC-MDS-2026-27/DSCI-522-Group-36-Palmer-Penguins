# Makefile for the Palmer penguins analysis
# run everything:      make all
# delete all outputs:  make clean

.PHONY: all clean publish

# run the whole analysis from top to bottom, including publishing the report
all: publish

# delete everything the pipeline made so `make all` starts fresh (keeps docs/)
clean:
	rm -f data/raw/penguins.csv
	rm -f data/processed/penguins_train.csv data/processed/penguins_test.csv
	rm -f results/summary_table.csv results/mass_boxplot.png results/bill_depth_scatter.png
	rm -f results/model_results.csv
	rm -rf results/models
	rm -f analysis/penguins-analysis.html analysis/penguins-analysis.pdf
	
# download the raw Palmer penguins data
data/raw/penguins.csv: scripts/download_data.py
	uv run python scripts/download_data.py \
		--url https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv \
		--write-to data/raw/penguins.csv

# validate, clean and split the raw data into train and test sets
data/processed/penguins_train.csv data/processed/penguins_test.csv: data/raw/penguins.csv scripts/clean_split_data.py
	uv run python scripts/clean_split_data.py \
		--raw-data data/raw/penguins.csv \
		--data-to data/processed \
		--seed 522

# make the exploratory summary table and figures from the training data
results/summary_table.csv results/mass_boxplot.png results/bill_depth_scatter.png: data/processed/penguins_train.csv scripts/eda.py
	uv run python scripts/eda.py \
		--train-data data/processed/penguins_train.csv \
		--results-to results

# fit and evaluate a k-NN model for each species; save the models and results table
results/model_results.csv results/models/knn_adelie.pickle results/models/knn_chinstrap.pickle results/models/knn_gentoo.pickle: data/processed/penguins_train.csv data/processed/penguins_test.csv scripts/fit_evaluate_model.py
	uv run python scripts/fit_evaluate_model.py \
		--train-data data/processed/penguins_train.csv \
		--test-data data/processed/penguins_test.csv \
		--model-to results/models \
		--results-to results \
		--seed 522

# render the report; rerun when the .qmd or any figure/table it shows changes
analysis/penguins-analysis.html: analysis/penguins-analysis.qmd results/summary_table.csv results/mass_boxplot.png results/bill_depth_scatter.png results/model_results.csv
	uv run quarto render analysis/penguins-analysis.qmd

# publish: copy the rendered report to docs/ so GitHub Pages serves it
publish: docs/index.html

docs/index.html: analysis/penguins-analysis.html
	mkdir -p docs
	cp analysis/penguins-analysis.html docs/index.html
	touch docs/.nojekyll