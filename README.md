# Python Data Analysis and Visualization

This repository is a collection of Python lessons, Jupyter notebooks, datasets, and small analysis projects. It covers Python fundamentals, NumPy, pandas, Matplotlib, Seaborn, and Plotly.

## Project areas

* `Python/` — Python fundamentals, functions, collections, file handling, and HTTP requests
* `Numpy/` — arrays, indexing, sampling, mathematical operations, and linear algebra
* `Pandas/` — DataFrames, data cleaning, exercises, and Titanic analysis
* `Matplotlib/` — plotting lessons and a Titanic visualization notebook
* `Seaborn/` — statistical plotting lessons
* `plotly/` — interactive chart lessons
* `Project/` — airline dataset and exploratory visualizations
* `Visualization/` — visualization principles and storytelling
* `PythonDataScienceHandbook/` — included reference material with its own licenses and requirements

## Set up

Use Python 3.9 or newer. Create an environment and install the project dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Open notebooks in VS Code with the Jupyter extension or another Jupyter front end. Some older lesson notebooks read data files by filename, so set their working directory to the folder containing the dataset. Seaborn's sample-data examples may need an internet connection the first time they download a dataset.

## Check the project

Run the built-in read-only checks from the repository root:

```bash
python scripts/check_project.py
```

The checker validates Python syntax, notebook JSON and code-cell syntax, CSV row widths, and PDF, Excel, and image file integrity. It skips the bundled handbook and the local virtual environment. Saved notebook error outputs are reported as warnings because some lessons intentionally demonstrate errors.

## Author

Vikky
