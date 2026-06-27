# htp-yield-model

<a target="_blank" href="https://cookiecutter-data-science.drivendata.org/">
    <img src="https://img.shields.io/badge/CCDS-Project%20template-328F97?logo=cookiecutter" />
</a>

Crop yield prediction using satellite data with machine learning approach

## Project Organization
This project follows standard cookiecutter-data-science template, more info at https://cookiecutter-data-science.drivendata.org/

```
├── LICENSE            <- Open-source license if one is chosen
├── Makefile           <- Makefile with convenience commands like `make data` or `make train`
├── README.md          <- The top-level README for developers using this project.
├── data
│   ├── external       <- Data from third party sources.
│   ├── interim        <- Intermediate data that has been transformed.
│   ├── processed      <- The final, canonical data sets for modeling.
│   └── raw            <- The original, immutable data dump.
│
├── docs               <- A default mkdocs project; see www.mkdocs.org for details
│
├── models             <- Trained and serialized models, model predictions, or model summaries
│
├── notebooks          <- Jupyter notebooks. Naming convention is a number (for ordering),
│                         the creator's initials, and a short `-` delimited description, e.g.
│                         `1.0-jqp-initial-data-exploration`.
│
├── pyproject.toml     <- Project configuration file with package metadata for 
│                         htp_yield_model and configuration for tools like black
│
├── references         <- Data dictionaries, manuals, and all other explanatory materials.
│
├── reports            <- Generated analysis as HTML, PDF, LaTeX, etc.
│   └── figures        <- Generated graphics and figures to be used in reporting
│
├── requirements.txt   <- The requirements file for reproducing the analysis environment, e.g.
│                         generated with `pip freeze > requirements.txt`
│
├── setup.cfg          <- Configuration file for flake8
│
└── htp_yield_model   <- Source code for use in this project.
    │
    ├── __init__.py             <- Makes htp_yield_model a Python module
    │
    ├── config.py               <- Store useful variables and configuration
    │
    ├── dataset.py              <- Scripts to download or generate data
    │
    ├── features.py             <- Code to create features for modeling
    │
    ├── modeling                
    │   ├── __init__.py 
    │   ├── predict.py          <- Code to run model inference with trained models          
    │   └── train.py            <- Code to train models
    │
    └── plots.py                <- Code to create visualizations
```

--------

## Setup

```
conda env create -f environment.yml
conda activate htp-yield
pip install apache-airflow mlflow
pip install -e .
```

`apache-airflow` and `mlflow` aren't in `environment.yml` — install them manually as above. After installing new packages, update `environment.yml` (see "Updating environment.yml" below) so the file stays in sync.

## Running the pipeline manually (no Airflow)

Useful for testing each step in isolation:

```
python htp_yield_model/data/generate_weather_data.py
python htp_yield_model/features/build_features.py
python htp_yield_model/modeling/train.py
python htp_yield_model/modeling/evaluate.py
python htp_yield_model/modeling/predict.py
```

Each step reads/writes CSVs under `data/raw/` and `data/processed/`. `train.py` and `evaluate.py` log to MLflow (see below).

## Running with Airflow

The DAG lives at `dags/crop_yield_dag.py` and chains the same five steps: `generate_data → build_features → train_model → evaluate_model → make_predictions`.

1. Point Airflow at this project's DAG (one-time):
   ```
   mkdir -p ~/airflow/dags
   ln -sf "$(pwd)/dags/crop_yield_dag.py" ~/airflow/dags/crop_yield_dag.py
   ```
2. Start Airflow:
   ```
   airflow standalone
   ```
   This initializes the metadata DB on first run, prints an admin password to the terminal (also saved to `~/airflow/simple_auth_manager_passwords.json.generated`), and starts the scheduler + API server.
3. Open `http://localhost:8080`, log in as `admin`, find `daily_yield_prediction`, unpause it, and trigger it manually.
4. Check for DAG parsing problems any time with:
   ```
   airflow dags list-import-errors
   ```

## MLflow

MLflow tracks experiments under the `crop_yield_prediction` experiment, backed by a SQLite store at `mlflow.db` in the project root (pinned via `mlflow.set_tracking_uri()` in `train.py`/`evaluate.py`/`predict.py`, so it's consistent regardless of the caller's working directory — important since Airflow tasks don't run from this directory by default).

Browse runs with the MLflow UI:
```
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
```
Then open `http://localhost:5000`.

`evaluate.py` and `predict.py` look up the most recent run in the experiment via `mlflow.search_runs(...)` rather than relying on `mlflow.active_run()`, since each Airflow task runs in its own process with no shared run context.

## Updating environment.yml

`environment.yml` should reflect every package actually used by the project. After installing something new with `pip install <pkg>` or `conda install <pkg>`, regenerate the file:

Run this with the env already activated:

```
conda env export --no-builds | grep -v "^prefix:" > environment.yml
```

- `--no-builds` drops build-string hashes (e.g. `=py310h123abc_0`) so the file stays portable across machines/OSes.
- The `grep -v "^prefix:"` strips the machine-specific `prefix:` line that conda otherwise appends.
- This captures conda *and* pip-installed packages — pip ones land in the `- pip:` section automatically, same place `python-dotenv`/`mkdocs` already are.

Review the diff before committing — `conda env export` tends to pin every transitive dependency, which makes diffs noisy; manually trim it back to direct dependencies if you want a leaner file.

