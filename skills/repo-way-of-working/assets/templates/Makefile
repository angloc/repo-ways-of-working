# Tool pins. The ecosystem pin (the toolchain line of go.mod) is not repeated here.
STATICCHECK := honnef.co/go/tools/cmd/staticcheck@<version>
GOVULNCHECK := golang.org/x/vuln/cmd/govulncheck@<version>

COVERAGE_FLOOR := 95
VERSION_TAG    ?= v0.0.0
VERSION        := $(VERSION_TAG:v%=%)
DIST           := dist
BUILD          := build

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
	@if ! command -v jq > /dev/null; then \
		sudo=; if [ "$$(id -u)" != 0 ]; then sudo=sudo; fi; \
		$$sudo apt-get update && $$sudo apt-get install -y --no-install-recommends jq; \
	fi
	go mod download

verify: check-format lint vulnerability-check test docs-check

check-format:
	@unformatted="$$(gofmt -l .)"; if [ -n "$$unformatted" ]; then echo "gofmt: run make fmt for:"; echo "$$unformatted"; exit 1; fi

lint:
	go vet ./...
	go run $(STATICCHECK) ./...

vulnerability-check:
	go run $(GOVULNCHECK) ./...

# package builds every deliverable once, into dist/. Add the build commands
# with the first deliverable.
package:
	rm -rf $(DIST)
	mkdir -p $(DIST)
	@if [ -n "$$(ls -A $(DIST))" ]; then (cd $(DIST) && find . -type f ! -name SHA256SUMS -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum -- > SHA256SUMS); fi

# test packages, then runs every test with the timeout of the Go profile, and
# applies the coverage floor. A skipped test fails the target.
test: package
	mkdir -p $(BUILD)
	@status=0; go test -timeout 60s -vet=off -count=1 -json -coverpkg=./... -coverprofile=$(BUILD)/cover.out ./... > $(BUILD)/test.json || status=$$?; \
	jq -j 'select(.Action == "output") | .Output' $(BUILD)/test.json | { grep -v -E '^(=== |[[:space:]]*--- PASS)' || true; }; \
	skipped="$$(jq -r 'select(.Action == "skip" and .Test != null) | .Package + " " + .Test' $(BUILD)/test.json)"; \
	if [ -n "$$skipped" ]; then echo "skipped tests:"; echo "$$skipped"; exit 1; fi; \
	exit $$status
	@total="$$(go tool cover -func=$(BUILD)/cover.out | awk '/^total:/ {sub("%", "", $$3); print $$3}')"; \
	echo "coverage: $$total% (floor $(COVERAGE_FLOOR)%)"; \
	awk -v t="$$total" -v f="$(COVERAGE_FLOOR)" 'BEGIN { exit !(t + 0 >= f) }' || { echo "coverage is below the floor"; exit 1; }

fmt:
	gofmt -w .

docs-check: package
	go run ./cmd/doccheck . $(DIST)
