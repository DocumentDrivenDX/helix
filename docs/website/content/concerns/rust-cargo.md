---
title: "Rust + Cargo"
slug: rust-cargo
generated: true
aliases:
  - /reference/glossary/concerns/rust-cargo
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

- **Toolchain**: Rust latest stable, Edition 2024; `rust-toolchain.toml` locked to `workspace.package.rust-version`
- **Build**: Cargo workspace (`resolver = "2"`), `[workspace.dependencies]`, `cargo deny`, `cargo machete`
- **Errors / Config**: `thiserror` (libs), `anyhow` (bins); `figment` → central `serde` `Config`, `secrecy::SecretString` for secrets

## Constraints

- Gates: `cargo clippy --workspace --all-targets --no-deps -- -D warnings`, `cargo fmt --all -- --check`, `cargo deny check` (licenses, advisories, registries), `cargo machete`.
- Run repo-owned Rust commands via a pinned-toolchain wrapper; never rely on ambient `rustc`/`cargo` on `PATH`.
- Every crate sets `[lints] workspace = true` and consumes deps via `{ workspace = true }`.
- `unsafe` blocks require a `// SAFETY:` precondition and a local `#[expect(unsafe_code, reason = "...")]` where needed; no `.unwrap()` in libs (`?`/explicit handling); `///` docs only on externally consumed public API.
- Build one central `Config` (`config.rs`, typed defaults/required) once in `main` and pass in — no `std::env::var`/`env::vars` outside config module, no global singletons in libs; fail at startup on missing/invalid config.
- `twelve-factor` layering: `Default` → `config/default.toml` → `config/<env>.toml` → env (`dotenvy` dev-only, never in libs); `secrecy::SecretString` blocks `Debug`/`Display` leaks.

## Clippy Lint Policy

- `[workspace.lints.clippy]`: `all`, `pedantic`, `nursery` = `warn`; `unwrap_used`, `todo`, `unimplemented`, `dbg_macro`, `print_stdout` = `deny`. Document workspace `allow` overrides in `Cargo.toml`.
- `[workspace.lints.rust]`: `unsafe_code`, `unused_must_use` = `deny`; `dead_code` = `warn`; `missing_docs` = `warn` only for externally consumed library crates.

## Profile Conventions

- `dev`: fast builds, `debug = 1`, deps `opt-level = 1`
- `release`: `lto = "thin"`, `codegen-units = 8`, `strip = true`
- `release-dist` (CI): `lto = "fat"`, `codegen-units = 1`, `panic = "abort"`
- `profiling`: inherits `release`, `debug = 1`, `strip = false`

## When to use

Performance-critical systems, CLIs, and infrastructure needing memory safety and zero-cost abstractions. Baseline minimum; tighten `[profile]` or deny lints as needed.

## Artifact Impact

- `TD`: workspace lints, `thiserror`/`anyhow`, `unsafe` policy, profiles, central `Config` + config-key contract (owner/source per key)

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Specify MSRV explicitly; it must be stable enough for CI and local dev
- Identify crates that are libraries vs binaries — error handling strategy differs
- If concurrency correctness is a requirement, plan for `loom`-based testing

## Design
- Organize as a Cargo workspace; every logical component is its own crate
- All inter-crate dependencies declared in `[workspace.dependencies]`
- Separate `crates/` (libraries) from `tools/` or `bin/` (binaries/CLIs) in workspace layout
- Design error types using `thiserror` for library crates; surface errors with `anyhow` in binaries
- Centralize configuration in one `Config` struct (`#[derive(Deserialize)]`); layering per `twelve-factor` via `figment`: `Serialized::defaults`, `Toml::file("config/default.toml")`, `Toml::file("config/<env>.toml")`, then `Env::prefixed("APP_")`
- The config module reads `APP_ENV` via `std::env::var` once, before building the `figment` chain, to pick `config/<env>.toml`; that one read is covered by the module's existing `#[expect(clippy::disallowed_methods, reason = "the sanctioned APP_ENV read selects the config file")]`
- CLI binaries: `clap` flags (with `#[arg(env = ...)]` only for CLI-only keys, inside the config module) feed the one `Config`
- Prefer newtypes and strong typing over stringly-typed parameters
- Concurrent state: prefer `Arc<Mutex<T>>` or `dashmap` for shared state; use `loom` for model-checking critical sections

## Implementation
- Run all commands through the pinned-toolchain wrapper script (e.g. `scripts/with-pinned-rust.sh cargo ...`)
- Every new crate must include `[lints] workspace = true` in its `Cargo.toml`
- Style: inline format args (`format!("{x}")`), method refs over closures (`.map(String::as_str)`), explicit match arms over wildcards, collapse nested ifs
- Read configuration only through the injected `Config`; ban `std::env::var` outside the config module (clippy `disallowed_methods`: list `std::env::var`, `std::env::var_os`, `std::env::vars`, and `std::env::vars_os` under `disallowed-methods` in `clippy.toml`; the config module opts out with a local `#[expect(clippy::disallowed_methods, reason = "...")]`)
- No `println!`/`eprintln!` for operational output — use `tracing` events
- No `.unwrap()` or `.expect()` in library code; in binary code, only at startup with a clear message
- `unsafe` blocks: add a `// SAFETY:` precondition comment explaining invariants, use a reasoned local `#[expect(unsafe_code, reason = "...")]` where needed, and record the decision in the design record or ADR
- Adding a dependency: add to `[workspace.dependencies]` first, reference with `{ workspace = true }`, then run `cargo deny check` and `cargo machete`

## Testing
- Unit tests in `#[cfg(test)]` modules within the source file
- Integration tests in `tests/integration/`; contract/E2E tests in separate crates
- Use `proptest` for property-based testing of pure functions and data invariants
- Use `loom` for model-checking concurrent code (mutex invariants, atomic correctness)
- Use `rstest` for parameterized test cases
- Use `insta` for snapshot testing of complex outputs
- Use `testcontainers` for tests requiring real external services (databases, message queues)
- Tests construct `Config` directly or via `figment::Jail`; never depend on a developer's `.env`
- Use `tempfile` for filesystem fixtures; never hard-code paths
- Run focused tests first: `cargo test -p <crate> <test_name>`, then full suite
- Coverage: `cargo llvm-cov` for source-line coverage gating

## Quality Gates (pre-commit / CI)
- `cargo fmt --all -- --check`
- `cargo clippy --workspace --all-targets --no-deps -- -D warnings -D clippy::todo -D clippy::unimplemented -D clippy::dbg_macro -D clippy::print_stdout -D clippy::unwrap_used`
- `cargo deny check`
- `cargo machete crates tools` (or workspace equivalent)
- `cargo test --workspace` (excluding infra-dependent suites in pure-unit CI)

## Performance
- Benchmark with `criterion` (statistical) or a custom bench harness
- Profile with `[profile.profiling]` + `cargo flamegraph` or `pprof`
- Do not claim performance improvements without exact benchmark command and output
- Local storage/throughput targets take precedence over remote-tier optimizations until explicitly promoted
