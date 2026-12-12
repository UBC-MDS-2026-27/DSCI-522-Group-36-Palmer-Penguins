# Changelog

Fixes made in response to feedback on our project.

| Feedback | Given by | What we changed | Evidence | Fixed by |
|----|----|----|----|----|
| No justification for the choice of k (odd values 1–19) or 5-fold cross-validation. | Peer review (maxineparedes) | Explained the choices in the Methods section. | PR #71 | fifoooooo |
| The report doesn't discuss its limitations. | Peer review (maxineparedes) | Added limitations on removing penguins with missing sex and the 2007–2009 data period to the Discussion. | PR #71 | fifoooooo |
| CONTRIBUTING.md doesn't say how users can get support. | Peer review (maxineparedes) | Added a "Getting Help" section to CONTRIBUTING.md. | PR #72 | fifoooooo |
| The Discussion suggests logistic regression for probability scores, but k-NN also supports predict_proba(). | Peer review (ChengyanZhao289) | Explained in the Discussion how k-NN probability estimates could flag uncertain predictions for DNA testing. | PR #75 | rachelyan419 |
| GridSearchCV uses cv=5, which does not shuffle, so the seed in fit_evaluate_model.py had no effect on the cross-validation splits. | Peer review (ChengyanZhao289) | Added a seed argument to tune_knn (src/tune_knn.py) that builds StratifiedKFold(n_splits=cv, shuffle=True, random_state=seed), passed the seed from scripts/fit_evaluate_model.py, removed the unused np.random.seed(seed) call, updated the --seed help text, and added tests in tests/test_tune_knn_seed.py. | PR #76 | DHZhang123 |
| Running `black --check scripts src tests` showed that several files did not follow Black formatting. | Peer review (patlipas) | Formatted scripts/eda.py, scripts/fit_evaluate_model.py, src/make_summary_table.py, src/tune_knn.py, tests/test_make_summary_table.py and tests/test_tune_knn.py with Black. | PR #77 | lvifeng |
| The Results section contained an unfilled placeholder sentence | TA - Milestone 1 | Removed the placeholder sentence from the Results in analysis/penguins-analysis.qmd, then re-rendered the report when polishing the report in M4 part3. | PR #70 | lvifeng |
| Add instructions for opening the rendered report from the command line. | TA - Milestone 2 | Added commands to open the HTML and PDF report on macOS, Windows and Linux to step 5 of the README. | PR #78 | lvifeng |
| Table 2 reports only the mean cross-validation accuracy, not how much it varies across the five folds. | Peer review (ChengyanZhao289) | Added the standard deviation of the cross-validation accuracy (CV SD) to the results table and explained in the Results why it is largest for Chinstrap penguins. | PR #80 | rachelyan419 |
| The report lists the authors as "DSCI 522 Group 36" instead of everyone's names. | Peer review (ParvaFarsani) | Listed all four authors by name in the report. | PR #81 | rachelyan419 |
