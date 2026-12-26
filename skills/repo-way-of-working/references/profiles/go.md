# Go profile

- Format and lint: `gofmt -l`, failing on any output; `go vet`; one pinned linter (staticcheck or golangci-lint).
- Static security rules: `gosec ./...`, pinned.
- Test: `go test -timeout 60s -vet=off ./...` (`lint` runs `go vet`). The timeout limits the test binary of each package.
- Skipped tests: `go test -json` reports skipped tests.
- Coverage: `-coverpkg=./...` with `-coverprofile` for in-process tests, so that calls across packages count; `go build -cover` with `GOCOVERDIR` and `go tool covdata` for built binaries. Platform-specific files carry build constraints, so CI neither compiles nor measures them.
- Platform selection: build constraints.
- Vulnerabilities: `govulncheck ./...`.
- Update delay: the Go toolchain has no setting. Before adding or raising a version by hand, check the `Time` that `go list -m -json <module>@<version>` reports.
- Toolchain: the `go` and `toolchain` lines of `go.mod`. Commit `go.sum`.
- Code: a design module is one Go package; the Go module is the whole repository. `cmd/<program>` holds only a thin `main` for each executable. Private packages live under `internal/<package>`. Packages meant for external import live outside `internal/`. Name each package for the decision that the package hides (short, lower case, never `util` or `common`); the package comment is the head comment of the module. Each exported identifier has a doc comment that begins with the identifier. Tests sit beside the code in `_test.go` files. Shared fixtures and helpers live in an internal helper package or a `_test.go` file, and each helper calls `t.Helper()`. Use `t.TempDir()` for files and `TestMain` for expensive shared setup.
- Install: the base image is the official `golang` image (Go 1.21 or later). `install` reads `Makefile`, `go.mod` and `go.sum`. `GOTOOLCHAIN=auto` fetches the toolchain of the `toolchain` line when the installed Go is older. `install` runs `go mod download`. Pinned tools run with `go run <tool>@<version>`.
- Version mapping: the application version is the tag without the leading `v`, verbatim (`1.2.3`, or `1.2.3-rc.1`). `package` passes `VERSION_TAG` through `-ldflags "-X <package>.Version=<value>"`. `go.mod` carries no version. An importable module at major version 2 or above needs the `/vN` suffix on the module path.
