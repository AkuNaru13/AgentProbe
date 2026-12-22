.PHONY: build docker-build up down reset logs test lint audit clean

build docker-build:
	docker compose build

up:
	docker compose up -d --remove-orphans

down:
	docker compose down

reset:
	docker compose down -v

logs:
	docker compose logs -f --tail=100

test:
	python -m pytest -q

lint:
	ruff check .
	npm --prefix frontend run lint
ifneq ($(wildcard build/a11y/node_modules/eslint-plugin-jsx-a11y),)
	node scripts/check-a11y.cjs
endif

audit:
	python scripts/audit.py

clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage coverage-badge.svg

.PHONY: security-scan
security-scan:
	bash scripts/security_scan.sh

.PHONY: release
release:
	python scripts/release.py check
	$(MAKE) lint
	$(MAKE) test
	bash scripts/local_smoke_test.sh
	python scripts/release.py package
