.PHONY: run test benchmark
run:
	PYTHONPATH=src python3 -m bond_engine.cli < data/sample_bonds.json

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

benchmark:
	python3 benchmarks/run_benchmark.py
