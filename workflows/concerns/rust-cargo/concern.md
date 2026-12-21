# Concern: Rust + Cargo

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
