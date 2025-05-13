# Makefile for Quant Finance Application
# Author: David Orosco
# Date: May 12, 2025

# Python interpreter
PYTHON = python3

# Application variables
MAIN_MODULE = main.py
TEST_DIR = tests
TEST_MAIN = run_tests.py

SRC_DIR := src

# Color codes for terminal output
GREEN = \033[0;32m
YELLOW = \033[0;33m
CYAN = \033[0;36m
NC = \033[0m # No Color

# Main targets
.PHONY: help run test test-all test-database test-sde test-main clean lint

# Default target - show help
help:
	@echo "${CYAN}Quant Finance Application Makefile${NC}"
	@echo ""
	@echo "Available commands:"
	@echo "  ${GREEN}make run${NC}          - Run the main application"
	@echo "  ${GREEN}make test${NC}         - Run all tests (alias for test-all)"
	@echo "  ${GREEN}make test-all${NC}     - Run all tests"
	@echo "  ${GREEN}make test-database${NC}   - Run only database tests"
	@echo "  ${GREEN}make test-sde${NC}     - Run only SDE estimation tests"
	@echo "  ${GREEN}make test-main${NC}    - Run only main module tests"
	@echo "  ${GREEN}make lint${NC}         - Check code style with flake8"
	@echo "  ${GREEN}make clean${NC}        - Remove Python cache files"
	@echo ""

# Run the main application
run:
	@echo "${YELLOW}Running main application...${NC}"
	$(PYTHON) $(MAIN_MODULE)
	@echo "${GREEN}Done.${NC}"

# Run all tests
#test: test-all
test: test-database

test-all:
	@echo "${YELLOW}Running all tests...${NC}"
	$(PYTHON) $(TEST_MAIN)
	@echo "${GREEN}All tests completed.${NC}"

# Run specific test modules
test-database: venv
	@echo "${YELLOW}Running database tests...${NC}"
	. $(SRC_DIR)/.venv/bin/activate \
	&& $(PYTHON) -m $(TEST_DIR).test_database
	@echo "${GREEN}Database tests completed.${NC}"

test-sde:
	@echo "${YELLOW}Running SDE estimation tests...${NC}"
	$(PYTHON) -m $(TEST_DIR).test_sde_estimation
	@echo "${GREEN}SDE estimation tests completed.${NC}"

test-main:
	@echo "${YELLOW}Running main module tests...${NC}"
	$(PYTHON) -m $(TEST_DIR).test_main
	@echo "${GREEN}Main module tests completed.${NC}"

# Lint code with flake8 (you need to install flake8: pip install flake8)
lint:
	@echo "${YELLOW}Linting code...${NC}"
	flake8 *.py $(TEST_DIR)/*.py
	@echo "${GREEN}Linting completed.${NC}"

# Clean Python cache files
clean:
	@echo "${YELLOW}Cleaning Python cache files...${NC}"
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name "*.egg" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type d -name ".tox" -exec rm -rf {} +
	@echo "${GREEN}Cleaning completed.${NC}"


# =============================================================

venv: $(SRC_DIR)/.venv/touchfile

$(SRC_DIR)/.venv/touchfile: $(SRC_DIR)/requirements.txt
	python3 -m venv $(SRC_DIR)/.venv
	. $(SRC_DIR)/.venv/bin/activate; pip install -Ur $(SRC_DIR)/requirements.txt
	touch $(SRC_DIR)/.venv/touchfile
