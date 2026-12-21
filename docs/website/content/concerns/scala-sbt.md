---
title: "Scala + sbt"
slug: scala-sbt
generated: true
aliases:
  - /reference/glossary/concerns/scala-sbt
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

- **Toolchain**: Scala 2.x (pinned), `sbt` + `sbt-dynver` (git tags; `-SNAPSHOT` on dirty/untagged commits), `scalafmt`, `scalafix` (`OrganizeImports`)
- **Testing & effects**: ScalaTest (primary); ZIO (where applicable)
- **Config**: `zio-config` 4.x (typesafe/magnolia) → ZIO `ConfigProvider`, one central config case class (`pureconfig` for non-ZIO) — NOT scattered `sys.env`/`System.getenv`

## Constraints

- Gates: `scalafmtCheckAll` (zero diff), `scalafixAll OrganizeImports`; no uncommitted changes reaching CI with a clean version string
- Build: cap concurrent tasks at `(nproc / 2) - 1` (min 2); configure `pushRemoteCacheTo` for incremental CI; declare explicit dependency schemes to prevent eviction noise
- Config: one central case class (e.g. `AppConfig.scala`) with `deriveConfig`, typed fields, defaults, and required markers; load once as `ZLayer` at app edge and inject (no `sys.env`/`System.getenv` or ad hoc `ConfigProvider` reads elsewhere)
- Secrets & layering: `Config.Secret` (or redacting type); missing/invalid config fails at layer construction. `twelve-factor` layering: env/secret-file > `application-<env>.conf` > `application.conf`/`reference.conf`; local dev uses IDE/sbt run config, not `.env`

## When to use

Existing Scala/sbt projects; new Scala services default to ZIO + sbt. Projects migrating Scala → TypeScript prefer `typescript-bun` for new code and keep `scala-sbt` only for remaining Scala surface.

## Artifact Impact

- TD: `sbt-dynver` versioning, format/lint gates, build-cache/concurrency rules, central config case class + config-key contract (owner/source per key)

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Identify whether the project is greenfield Scala or has a migration plan to another runtime
- If mid-migration, scope new work to the target stack and minimize new Scala surface

## Design
- Organize as an sbt multi-project build; each logical module is a subproject
- Depend on ZIO for effect management, ZIO JSON for serialization where applicable
- Centralize configuration in one case class with `deriveConfig` (zio-config-magnolia) and load it via `ConfigProvider` as a `ZLayer`. Typesafe Config has no built-in per-environment file convention, so build the file layer explicitly in the config module: read `APP_ENV` once via `sys.env`, then `ConfigFactory.parseResources(s"application-$env.conf").withFallback(ConfigFactory.load())` (the latter already merges `application.conf` over `reference.conf`), wrapped with `TypesafeConfigProvider.fromTypesafeConfig`; compose an environment/secret-file `ConfigProvider` ahead of it with `orElse` (layering per `twelve-factor`)
- Define portable contracts at service seams to enable incremental migration

## Implementation
- Format before commit: run `scalafmtAll` + `scalafixAll OrganizeImports` (or the combined alias)
- Use `sbt-dynver` for versioning; do not hardcode version strings
- `dynverSeparator := "-"` for Docker compatibility
- `packageTimestamp := Package.gitCommitDateTimestamp` for reproducible artifacts
- Read configuration only by depending on the config layer; ban `sys.env`/`System.getenv` outside the config module (scalafix `DisableSyntax.regex` with patterns for `System\\.getenv`, `sys\\.env`, and `ConfigProvider\\.envProvider`; it is syntactic, so make the config module its own subproject whose `scalafixConfig` file omits these patterns, instead of suppressing them in source)
- Exclude `.bloop`, `.cache`, `.targets`, `.metals` from IDE indexing

## Testing
- Framework: ScalaTest
- Config in tests: provide `ConfigProvider.fromMap(...)` or a test `ZLayer`; never depend on a developer's local environment
- Property-based: ScalaCheck (if used)
- Run: `sbt test`
- CI: separate unit and integration suites; integration tests may require Docker services

## Quality Gates (pre-commit / CI)
- `sbt scalafmtCheckAll` — format check
- `sbt scalafixAll OrganizeImports` — import organization
- `sbt test` — unit test suite
- `sbt compile` — compile all subprojects

## Dependency Management
- Declare in `project/Dependencies.scala` or `build.sbt` with explicit `libraryDependencySchemes` for version conflicts
- Use `VersionScheme.Always` sparingly (only for known-safe upgrades)
- Remote cache: `pushRemoteCacheTo` reduces incremental CI time
