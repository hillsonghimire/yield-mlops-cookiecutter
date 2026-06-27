#################################################################################
# GLOBALS                                                                       #
#################################################################################

PROJECT_NAME = htp-yield-model
PYTHON_VERSION = 3.10
PYTHON_INTERPRETER = python

#################################################################################
# COMMANDS                                                                      #
#################################################################################

## Install Python dependencies
.PHONY: requirements
requirements:
	conda env update --name $(PROJECT_NAME) --file environment.yml --prune

## Delete all compiled Python files
.PHONY: clean
clean:
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf data/processed/*
	rm -rf models/*
	rm -rf mlruns

## Lint using ruff (use `make format` to do formatting)
.PHONY: lint
lint:
	ruff format --check
	ruff check

## Format source code with ruff
.PHONY: format
format:
	ruff check --fix
	ruff format

## Run tests
.PHONY: test
test:
	python -m unittest discover -s tests

# ## Set up Python interpreter environment
# .PHONY: create_environment
# create_environment:
# 	conda env create --name $(PROJECT_NAME) -f environment.yml
# 	@echo ">>> conda env created. Activate with:\nconda activate $(PROJECT_NAME)"

## Start Airflow webserver
.PHONY: airflow-webserver
airflow-webserver:
	airflow webserver --port 8080

## Start Airflow scheduler
.PHONY: airflow-scheduler
airflow-scheduler:
	airflow scheduler

## Test Airflow DAG tasks
.PHONY: airflow-test
airflow-test:
	airflow tasks test daily_yield_prediction generate_data 2023-01-01
	airflow tasks test daily_yield_prediction build_features 2023-01-01
	airflow tasks test daily_yield_prediction train_model 2023-01-01
	airflow tasks test daily_yield_prediction evaluate_model 2023-01-01
	airflow tasks test daily_yield_prediction make_predictions 2023-01-01

#################################################################################
# PROJECT RULES                                                                 #
#################################################################################

## Run the entire pipeline
.PHONY: all
all: requirements airflow-test

#################################################################################
# Self Documenting Commands                                                     #
#################################################################################

.DEFAULT_GOAL := help

define PRINT_HELP_PYSCRIPT
import re, sys; \
lines = '\n'.join([line for line in sys.stdin]); \
matches = re.findall(r'\n## (.*)\n[\s\S]+?\n([a-zA-Z_-]+):', lines); \
print('Available rules:\n'); \
print('\n'.join(['{:25}{}'.format(*reversed(match)) for match in matches]))
endef
export PRINT_HELP_PYSCRIPT

help:
	@$(PYTHON_INTERPRETER) -c "${PRINT_HELP_PYSCRIPT}" < $(MAKEFILE_LIST)