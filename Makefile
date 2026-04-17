.PHONY: install lint typecheck test test-integration test-unit ci clean format coverage gate

install:
	uv sync

lint:
	uv run ruff check src/ tests/
	uv run ruff format --check src/ tests/

format:
	uv run ruff format src/ tests/

typecheck:
	uv run pyright src/

test:
	uv run pytest tests/ -v --tb=short

test-integration:
	uv run pytest tests/integration/ -v --tb=short

test-unit:
	uv run pytest tests/unit/ -v --tb=short

coverage:
	uv run pytest tests/ --cov=docextract --cov-report=term --cov-fail-under=70

ci:
	act push --container-architecture linux/amd64

gate: lint typecheck test coverage

clean:
	rm -rf .eval/ .pytest_cache/ .ruff_cache/ __pycache__
	find . -type d -name __pycache__ -exec rm -rf {} +
