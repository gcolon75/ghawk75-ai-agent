.PHONY: help install lint format type-check test build deploy-dev deploy-prod clean

help:
	@echo "Available targets:"
	@echo "  install      - Install dependencies"
	@echo "  lint         - Run linting checks (ruff)"
	@echo "  format       - Format code (black)"
	@echo "  type-check   - Run type checking (mypy)"
	@echo "  test         - Run tests with coverage"
	@echo "  build        - Build SAM application"
	@echo "  deploy-dev   - Deploy to dev environment"
	@echo "  deploy-prod  - Deploy to prod environment"
	@echo "  clean        - Remove build artifacts"

install:
	pip install -r requirements.txt
	pip install ruff black mypy pytest pytest-asyncio pytest-cov moto

lint:
	ruff check app

format:
	black app tests

type-check:
	mypy app --ignore-missing-imports

test:
	pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html

build:
	sam build

deploy-dev:
	sam deploy --config-env default

deploy-prod:
	@echo "WARNING: Deploying to production!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		sam deploy --config-env prod; \
	fi

clean:
	rm -rf .aws-sam
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -f .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
