# Makefile for Project

# Default target runs tests first, then generates the workload canvas
make: test run

# Run the main application to generate workload_canvas.png
run:
	python3 main.py

# Discover and run all unittest files (e.g., test_min_heap.py)
test:
	python3 -m unittest discover -s . -p "test_*.py"

# Clean up temporary Python cache files and generated canvas outputs
clean:
	rm -rf __pycache__ *.pyc workload_canvas.png

.PHONY: all run test clean