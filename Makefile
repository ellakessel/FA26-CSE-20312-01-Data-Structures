# Makefile for the task manager

ifeq ($(OS),Windows_NT)
PYTHON ?= py -3
else
PYTHON ?= python3
endif

.DEFAULT_GOAL := test

# Run the desktop task manager
run:
	$(PYTHON) main.py

# Discover and run all unittest files (e.g., test_min_heap.py)
test:
	$(PYTHON) -m unittest discover -s . -p "test_*.py"

# Remove generated Python bytecode without deleting tracked files.
clean:
	$(PYTHON) -c "import pathlib, subprocess; tracked = set(subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0')); [p.unlink() for p in pathlib.Path('.').rglob('*.pyc') if '.git' not in p.parts and p.as_posix().lstrip('./') not in tracked]"

.PHONY: all run test clean
all: test