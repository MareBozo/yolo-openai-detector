# Minimal CI: lint, type-check, test. Assumes GitHub Actions; adapt or remove for
# other platforms. CPU-only; no model download required (tests use small fixtures).
name: ci

on:
  push:
    branches: [main]
  pull_request:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install dev dependencies
        run: |
          python -m pip install -U pip
          pip install -r requirements-dev.txt
      - name: Lint
        run: |
          ruff check .
          ruff format --check .
      - name: Type-check
        run: PYTHONPATH=src mypy || true   # tighten to required once PR-1 lands
      - name: Test
        run: PYTHONPATH=src pytest -q
