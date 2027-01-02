# Tool pins. The ecosystem pin (the toolchain line of go.mod) is not repeated here.
STATICCHECK := honnef.co/go/tools/cmd/staticcheck@<version>
GOVULNCHECK := golang.org/x/vuln/cmd/govulncheck@<version>
GOSEC       := github.com/securego/gosec/v2/cmd/gosec@<version>
# The checksum is of zizmor-x86_64-unknown-linux-gnu.tar.gz.
ZIZMOR_VERSION := <version>
ZIZMOR_SHA256  := <sha256>
# doccheck has the version of the edition. The checksum is in SHA256SUMS of the release.
DOCCHECK_VERSION := $(shell sed -n '1s/^Way-of-working edition: //p' POLICY.md)
DOCCHECK_SHA256  := <sha256>

COVERAGE_FLOOR := 95
VERSION_TAG    ?= v0.0.0
VERSION        := $(VERSION_TAG:v%=%)
DIST           := dist
BUILD          := build

export PATH := $(HOME)/.local/bin:$(PATH)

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
	@mkdir -p $(BUILD) $(HOME)/.local/bin
	curl -fsSL -o $(BUILD)/zizmor.tar.gz https://github.com/zizmorcore/zizmor/releases/download/v$(ZIZMOR_VERSION)/zizmor-x86_64-unknown-linux-gnu.tar.gz
	echo "$(ZIZMOR_SHA256)  $(BUILD)/zizmor.tar.gz" | sha256sum --check --quiet
	tar -xzf $(BUILD)/zizmor.tar.gz -C $(HOME)/.local/bin zizmor
	curl -fsSL -o $(BUILD)/doccheck https://github.com/angloc/repo-ways-of-working/releases/download/v$(DOCCHECK_VERSION)/doccheck_$(DOCCHECK_VERSION)_linux_amd64
	echo "$(DOCCHECK_SHA256)  $(BUILD)/doccheck" | sha256sum --check --quiet
	install -m 0755 $(BUILD)/doccheck $(HOME)/.local/bin/doccheck
	go mod download

verify: check-format lint vulnerability-check test docs-check

check-format:
	@unformatted="$$(gofmt -l .)"; if [ -n "$$unformatted" ]; then echo "gofmt: run make fmt for:"; echo "$$unformatted"; exit 1; fi

lint:
	go vet ./...
	go run $(STATICCHECK) ./...
	go run $(GOSEC) -quiet ./...
	zizmor --offline --no-progress .github

vulnerability-check:
	go run $(GOVULNCHECK) ./...

# package builds every deliverable once, into dist/. Only a repository with the
# content type release has the target. Add the build commands of the deliverables.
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
	doccheck . $(DIST) $(VERSION)
