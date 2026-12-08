# Concern: Scala + sbt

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
