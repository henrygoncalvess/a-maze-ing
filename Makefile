# The tools (flake8, mypy, pytest, build) are in the .venv virtual environment.
# The program itself only uses the Python standard library.
VENV = .venv
BIN = $(VENV)/bin
MYPY_FLAGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	--disallow-untyped-defs --check-untyped-defs

# Create the .venv and install the tools
install:
	python3 -m venv $(VENV)
	$(BIN)/pip install -r requirements.txt

run:
	python3 a_maze_ing.py config.txt

# Open the Python debugger: n = next line, s = step into, c = continue
debug:
	python3 -m pdb a_maze_ing.py config.txt

clean:
	rm -rf __pycache__ */__pycache__ .mypy_cache .pytest_cache
	rm -rf build dist *.egg-info

lint:
	$(BIN)/flake8 .
	$(BIN)/mypy . $(MYPY_FLAGS)

lint-strict:
	$(BIN)/flake8 .
	$(BIN)/mypy . --strict

test:
	$(BIN)/python -m pytest -q

# Build the mazegen .tar.gz in the project root
package:
	$(BIN)/python -m build --sdist --outdir .
	rm -rf *.egg-info

.PHONY: install run debug clean lint lint-strict test package
