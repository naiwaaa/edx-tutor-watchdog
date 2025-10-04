.DEFAULT_GOAL := help

PLUGIN := watchdog
VERSION = $(shell make --no-print-directory version)

COLOR=\033[0;32m
NC=\033[0m

OBJECTS := $$(find . -type f \( -name *.py -not -path './.venv/*' \))

###### Development

.PHONY: format
format: ## Format code
	@printf "\n${COLOR}=== Formatting code...${NC}\n"
	-poetry run pyupgrade --py36-plus $(OBJECTS)
	poetry run isort --settings-path pyproject.toml $(OBJECTS)
	poetry run black --config pyproject.toml ./

.PHONY: test
test: test-lint test-unit test-safety ## Run all tests by decreasing priority

.PHONY: test-lint
test-lint: ## Run code linting tests
	@printf "\n${COLOR}=== Running code linting tests...${NC}\n"
	poetry run pyupgrade --py36-plus $(OBJECTS)
	poetry run isort --settings-path pyproject.toml $(OBJECTS)
	poetry run black --config pyproject.toml --diff --check ./
	poetry run darglint -v 2 $(OBJECTS)
	poetry run flake8 --config setup.cfg $(OBJECTS)
	poetry run pylint --rcfile pyproject.toml $(OBJECTS)
	poetry run mypy --config-file setup.cfg $(OBJECTS)

.PHONY: test-unit
test-unit: ## Run unit tests
	@printf "\n${COLOR}=== Running unit tests...${NC}\n"
	@poetry run pytest

.PHONY: test-safety
test-safety: ## Run dependencies safety tests
	@printf "\n${COLOR}=== Running dependencies safety tests...${NC}\n"
	poetry check
	poetry run pip check
	poetry run safety check --full-report

###### Deployment

.PHONY: install
install: ## Install the plugin
	@printf "\n${COLOR}=== Installing $(PLUGIN) plugin...${NC}\n"
	@pipx inject tutor-openedx .
	@printf "\n${COLOR}=== Enabling $(PLUGIN) plugin...${NC}\n"
	@tutor plugins enable $(PLUGIN)
	@printf "\n${COLOR}=== Updating tutor configurations...${NC}\n"
	@tutor config save
	@printf "\n${COLOR}=== Initializing plugin...${NC}\n"
	@tutor $(PLUGIN) init

###### Clean up

.PHONY: clean
clean: clean-tmp disable ## Clean temporary files, directories and disable the plugin

.PHONY: clean-tmp
clean-tmp: ## Clean temporary files and directories
	@printf "\n${COLOR}=== Cleaning temporary files and directories...${NC}\n"
	@rm -rf dist
	@-find . -regex "^.*\(__pycache__\|\.pytest_cache\|\.?coverage\(\|\..*\)\)" -exec rm -rf {} +

.PHONY: disable
disable: ## Disable the plugin
	@printf "\n${COLOR}=== Disabling $(PLUGIN) plugin...${NC}\n"
	@tutor plugins disable $(PLUGIN)
	@printf "\n${COLOR}=== Updating tutor configurations...${NC}\n"
	@tutor config save

###### Additional commands

.PHONY: version
version: ## Print the current version
	@cat pyproject.toml | grep -o '\([0-9]\+\.\?\)\{3\}' | head -1

ESCAPE = 
.PHONY: help
help: ## Print this help
	@grep -E '^([a-zA-Z_-]+:.*?## .*|######* .+)$$' Makefile \
		| sed 's/######* \(.*\)/\n        $(ESCAPE)[1;31m\1$(ESCAPE)[0m/g' \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "\033[33m%-20s\033[0m %s\n", $$1, $$2}'
