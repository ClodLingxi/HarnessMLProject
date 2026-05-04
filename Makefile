.PHONY: prepare local-test final-output test validate

prepare:
	uv run --project . --directory . python scripts/prepare_data.py

local-test:
	uv run --project . --directory . python scripts/local_test.py

final-output:
	uv run --project . --directory . python scripts/final_output.py

test:
	uv run --project . --directory . python -m unittest discover tests

validate:
	python -m harness.main validate --project .
