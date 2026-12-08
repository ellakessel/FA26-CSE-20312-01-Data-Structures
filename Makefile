# Makefile for Project

# Default target runs tests first, then generates the workload canvas
make: test run

# Run the desktop task manager
run:
	python3 main.py

# Discover and run all unittest files (e.g., test_min_heap.py)
test:
	python3 -m unittest discover -s . -p "test_*.py"

# Clean up temporary Python cache files
clean:
	rm -rf __pycache__ *.pyc

.PHONY: all run test clean