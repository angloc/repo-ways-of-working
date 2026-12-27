# Tool pins. uv.lock pins every Python tool, and go.mod pins the Go toolchain.
UV_VERSION  := 0.11.32
STATICCHECK := honnef.co/go/tools/cmd/staticcheck@v0.8.2
GOVULNCHECK := golang.org/x/vuln/cmd/govulncheck@v1.11.0
GOSEC       := github.com/securego/gosec/v2/cmd/gosec@v2.31.0

COVERAGE_FLOOR := 95

VERSION_TAG ?= v0.0.0
VERSION     := $(VERSION_TAG:v%=%)
DIST        := dist
BUILD       := build
DOCCHECK    := $(DIST)/doccheck_$(VERSION)_linux_amd64

export PATH       := $(HOME)/.local/bin:$(PATH)
export PYTHONPATH := $(CURDIR)/src
export UV_LOCKED  := 1
export GOTOOLCHAIN := auto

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
	@for tool in jq shellcheck go:golang-go; do \
		if ! command -v $${tool%:*} > /dev/null; then \
			sudo=; if [ "$$(id -u)" != 0 ]; then sudo=sudo; fi; \
			$$sudo apt-get update && $$sudo apt-get install -y --no-install-recommends $${tool#*:}; \
		fi; \
	done
	python3 -m pip install --user --break-system-packages "uv==$(UV_VERSION)"
	uv sync --locked --no-install-project
	go mod download

verify: check-format lint vulnerability-check test docs-check

check-format:
	uv run ruff format --check src tests
	@unformatted="$$(gofmt -l *.go cmd internal)"; if [ -n "$$unformatted" ]; then echo "gofmt: run make fmt for:"; echo "$$unformatted"; exit 1; fi

lint:
	uv run ruff check src tests
	go vet ./...
	go run $(STATICCHECK) ./...
	go run $(GOSEC) -quiet ./...
	@for skill in skills/*/; do uv run skills-ref validate "$$skill"; done
	uv run python -m repoways.skilllint skills
	shellcheck scripts/*.sh
	@mkdir -p $(BUILD)/templates
	@for file in ci release; do sed 's/<sha>/0000000000000000000000000000000000000000/' skills/repo-way-of-working/assets/templates/$$file.yml > $(BUILD)/templates/$$file.yml; done
	uv run zizmor --offline --no-progress .github $(BUILD)/templates/{ci,release}.yml

# The audit leaves out skills-ref: it comes from a pinned commit, not from PyPI.
vulnerability-check:
	mkdir -p $(BUILD)
	uv export --locked --no-emit-project --no-emit-package skills-ref --no-hashes -o $(BUILD)/requirements.txt
	uv run pip-audit -r $(BUILD)/requirements.txt --no-deps --disable-pip
	go run $(GOVULNCHECK) ./...

# package builds every deliverable once, into dist/: one zip for each skill, and doccheck.
package:
	rm -rf $(DIST)
	mkdir -p $(DIST)
	uv run python -m repoways.packaging . $(VERSION) $(DIST)
	CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -buildvcs=false -ldflags "-s -w -X main.Version=$(VERSION)" -o $(DOCCHECK) ./cmd/doccheck
	@if [ -n "$$(ls -A $(DIST))" ]; then (cd $(DIST) && find . -type f ! -name SHA256SUMS -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum -- > SHA256SUMS); fi

# test packages, then runs every test once. For Python, the pytest configuration
# sets the timeout, conftest.py fails the run on a skipped test, and the coverage
# report applies the floor. For Go, the recipe does all three.
test: package
	rm -rf $(BUILD)/.coverage*
	uv run coverage run -m pytest
	uv run coverage combine --quiet
	uv run coverage report
	@status=0; DOCCHECK=$(CURDIR)/$(DOCCHECK) VERSION=$(VERSION) go test -timeout 60s -vet=off -count=1 -json -coverpkg=./... -coverprofile=$(BUILD)/cover.out ./... > $(BUILD)/test.json || status=$$?; \
	jq -j 'select(.Action == "output") | .Output' $(BUILD)/test.json | { grep -v -E '^(=== |[[:space:]]*--- PASS)' || true; }; \
	skipped="$$(jq -r 'select(.Action == "skip" and .Test != null) | .Package + " " + .Test' $(BUILD)/test.json)"; \
	if [ -n "$$skipped" ]; then echo "skipped tests:"; echo "$$skipped"; exit 1; fi; \
	exit $$status
	@total="$$(go tool cover -func=$(BUILD)/cover.out | awk '/^total:/ {sub("%", "", $$3); print $$3}')"; \
	echo "Go coverage: $$total% (floor $(COVERAGE_FLOOR)%)"; \
	awk -v t="$$total" -v f="$(COVERAGE_FLOOR)" 'BEGIN { exit !(t + 0 >= f) }' || { echo "Go coverage is below the floor"; exit 1; }

fmt:
	uv run ruff format src tests
	gofmt -w *.go cmd internal

docs-check: package
	$(DOCCHECK) . $(DIST) $(VERSION)
