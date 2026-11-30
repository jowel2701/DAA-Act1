PYTHON ?= python3
export PYTHONPATH := src

.PHONY: all test demo bench figures full clean

all:
	$(PYTHON) run.py

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	$(PYTHON) src/demo.py

bench:
	$(PYTHON) run.py --bench

figures:
	$(PYTHON) run.py --figures

full:
	$(PYTHON) run.py --full

clean:
	rm -rf src/__pycache__ tests/__pycache__
