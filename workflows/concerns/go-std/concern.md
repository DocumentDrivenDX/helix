# Concern: Go + Standard Toolchain

## Category
tech-stack

## Areas
all

## Slot
language-runtime

## Components

- **Toolchain**: Go (pinned in `go.mod`), `go build`/`go test` (build tags per test level), `gofmt`
- **Lint / Security**: `golangci-lint` (`.golangci.yml`), `gosec`, `govulncheck`
- **Config / CLI**: `koanf` → central `Config` (`caarlos0/env` for env-only tools; no `viper` globals); Cobra (CLIs)

## Constraints

- Gates: `gofmt -l .` (zero diff), `go vet ./...`, `golangci-lint run`, `govulncheck ./...`.
- Wrap errors (`fmt.Errorf("context: %w", err)`, no naked `return err`); no `panic` outside `main()`/init.
- Pass `context.Context` first for I/O or cancellation; define interfaces in consuming packages.
- Embed version via `-ldflags "-X main.Version=..."`.
- Central `Config` (`internal/config`) with typed fields, defaults, `Validate()` (or `go-playground/validator`); load/validate once in `main`, pass explicitly (no `os.Getenv`/`LookupEnv` outside config pkg, no globals; fail at startup).
- Redacting secret type (`String()`/`MarshalText` masked). `twelve-factor` layering: struct defaults → `config/default.yaml` → `config/<env>.yaml` → env (`godotenv` dev-only).

## Lint Policy (golangci-lint baseline)

- **Enabled**: `govet` (`enable-all`, no `fieldalignment`), `staticcheck`, `ineffassign`, `misspell`, `unconvert`, `gosec` (high severity/confidence), `gocritic` (`diagnostic`, `performance`, `style`), `forbidigo` (ban `os.Getenv`/`LookupEnv`/`Environ` outside config pkg and `_test.go`).
- **Disabled**: `wsl`, `wrapcheck`, `varnamelen`, `nlreturn`, `exhaustruct`, `paralleltest`, `testpackage`, `mnd`, `funlen`.
- **Excluded**: `.pb.go`, `.gen.go`, `mock_*.go`.

## When to use

All Go projects (CLIs, services, libraries): standard toolchain + `gofmt` with `golangci-lint` + `gosec` quality layer.

## Artifact Impact

- `TD`: error-wrapping, context-passing, consumer interfaces, lint baseline, central `Config` + config-key contract (owner/source per key)
