# Tool pins. uv.lock pins every Python tool, so only uv is pinned here.
UV_VERSION := 0.11.32

VERSION_TAG ?= v0.0.0
VERSION     := $(VERSION_TAG:v%=%)
DIST        := dist
BUILD       := build

export PATH       := $(HOME)/.local/bin:$(PATH)
export PYTHONPATH := $(CURDIR)/src
export UV_LOCKED  := 1

SHELL := bash
.SHELLFLAGS := -euo pipefail -c
.DEFAULT_GOAL := verify
.PHONY: install verify package test fmt check-format lint vulnerability-check docs-check

# install sets up the programs that the other targets call. It changes the
# machine, so it refuses to run outside a CI runner, a container or a
# dedicated virtual machine.
install:
	@if [ "$${CI:-}" != true ] && [ "$${DEDICATED_ENVIRONMENT:-}" != 1 ] && [ ! -e /.dockerenv ]; then \
		echo "install changes the machine. Run it in CI, in a container or in a dedicated virtual machine (set DEDICATED_ENVIRONMENT=1 there)."; \
		exit 1; \
	fi
	@for tool in jq shellcheck; do \
		if ! command -v $$tool > /dev/null; then \
			sudo=; if [ "$$(id -u)" != 0 ]; then sudo=sudo; fi; \
			$$sudo apt-get update && $$sudo apt-get install -y --no-install-recommends $$tool; \
		fi; \
	done
	python3 -m pip install --user --break-system-packages "uv==$(UV_VERSION)"
	uv sync --locked --no-install-project

verify: check-format lint vulnerability-check test docs-check

check-format:
	uv run ruff format --check src tests

lint:
	uv run ruff check src tests
	@for skill in skills/*/; do uv run skills-ref validate "$$skill"; done
	uv run python -m repoways.skilllint skills
	shellcheck scripts/*.sh
	uv run zizmor --offline --no-progress --config .github/zizmor.yml .github skills/*/assets/templates/{ci,release,dependabot}.yml

# The audit leaves out skills-ref: it comes from a pinned commit, not from PyPI.
vulnerability-check:
	mkdir -p $(BUILD)
	uv export --locked --no-emit-project --no-emit-package skills-ref --no-hashes -o $(BUILD)/requirements.txt
	uv run pip-audit -r $(BUILD)/requirements.txt --no-deps --disable-pip

# package builds every deliverable once, into dist/: one zip for each skill.
package:
	rm -rf $(DIST)
	mkdir -p $(DIST)
	uv run python -m repoways.packaging . $(VERSION) $(DIST)
	@if [ -n "$$(ls -A $(DIST))" ]; then (cd $(DIST) && find . -type f ! -name SHA256SUMS -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum -- > SHA256SUMS); fi

# test packages, then runs every test once under coverage.py. The pytest
# configuration sets the timeout, conftest.py fails the run on a skipped test,
# and the coverage report applies the floor.
test: package
	rm -rf $(BUILD)/.coverage*
	uv run coverage run -m pytest
	uv run coverage combine --quiet
	uv run coverage report

fmt:
	uv run ruff format src tests

docs-check: package
	uv run python -m repoways.doccheck . $(DIST) $(VERSION)
