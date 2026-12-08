---
title: "Go + Standard Toolchain"
slug: go-std
generated: true
aliases:
  - /reference/glossary/concerns/go-std
---

**Category:** Tech Stack · **Areas:** all

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Specify minimum Go version in `go.mod`
- Identify test levels needed: unit, integration (VCR/stubbed), functional (binary), E2E (live)
- If the project hits external HTTP APIs, plan for VCR recording in integration tests

## Design
- Package layout: `cmd/` for CLI entry points, `internal/` for application logic
- Define interfaces in the consumer package; return concrete types where practical
- Use minimal, consumer-driven interfaces
- Guard shared state explicitly; prefer immutable data; use `errgroup` for concurrent work
- Centralize configuration in one `Config` struct in `internal/config`, loaded once in `main`; layering per `twelve-factor` via `koanf` (struct defaults, `config/default.yaml`, `config/<env>.yaml`, then environment)
- The config package reads `APP_ENV` via `os.LookupEnv` once, before building the `koanf` layers, to pick `config/<env>.yaml`; that one read is covered by the package's existing `forbidigo` exclusion
- Embed version metadata: `Version`, `BuildTime`, `GitCommit` via `-ldflags`

## Implementation
- Formatting: `go fmt ./...` (run before every commit — enforced by `gofmt -l .` check)
- Error wrapping: `fmt.Errorf("context: %w", err)` — always add context
- Sentinel errors: define with `errors.New` for expected conditions; compare with `errors.Is`
- Concurrency: pass `context.Context` first; use `errgroup.WithContext` for fan-out; avoid goroutine leaks
- Read configuration only through the injected `Config`; `forbidigo` (`pattern: '^os\.(Getenv|LookupEnv|Environ)$'`, `analyze-types: true`) bans env reads; the `internal/config` package and `_test.go` files are exempted via `linters.exclusions.rules` path entries
- Logging: structured with `log/slog` (stdlib) or project-chosen structured logger; no `fmt.Print*` in library code
- No `panic` outside startup; in `main()`, convert panics to fatal log + exit

## Testing
- Run with: `go test ./...`
- Race detection: `go test -race ./...` for concurrent code
- Build tags for test levels:
  - (no tag): fast unit tests, no external deps
  - `-tags=integration`: VCR playback, no live APIs
  - `-tags=functional`: built binary CLI tests
  - `-tags=e2e`: live API tests (requires credentials)
- Tests build `Config` directly or via `t.Setenv`; never depend on a developer's `.env`
- Table-driven tests for pure functions
- HTTP stubs: VCR cassette recording (`VCR_MODE=record` to capture, `VCR_MODE=playback` for CI)
- Use `testify/assert` or `testify/require` for assertions; not bare `t.Fatal` comparisons
- Coverage: `go test -coverprofile=coverage.out ./...` + `go tool cover -func`; enforce project-adopted targets where applicable

## Quality Gates (pre-commit / CI)
- `go fmt ./...` (or `gofmt -l .` check)
- `go vet ./...`
- `golangci-lint run`
- `gosec ./...` (high severity/confidence)
- `govulncheck ./...`
- `go test -race ./...` (unit + integration tags)

## Dependency Management
- `go mod tidy` after any dependency change
- `go mod download` for reproducible builds
- No vendoring unless required by deployment constraints
- `govulncheck ./...` before releases
