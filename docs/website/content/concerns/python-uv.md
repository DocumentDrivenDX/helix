---
title: "Python + uv"
slug: python-uv
generated: true
aliases:
  - /reference/glossary/concerns/python-uv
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

- **Language & build**: Python (apps: deploy runtime, 3.12+ when allowed; libraries: lowest consumer Python); `uv` (`.venv` via `uv sync`; NOT pip/poetry/conda); `hatchling` + `uv-dynamic-versioning`
- **Quality & tests**: `ruff` (NOT flake8/pylint); `ty` (Astral; NOT mypy/pyright); `pytest` + `pytest-cov` + `hypothesis` (property-based)
- **Config**: `pydantic-settings` (TOML + env), single typed `Settings` class — NOT bare `os.environ`/`os.getenv`, direct `python-dotenv`, `dynaconf`, `configparser`

## Constraints

- Gates: `ty check`, `ruff check`, `ruff format --check`
- Metadata in `pyproject.toml` (no `setup.py`/`setup.cfg`); pin `.python-version`; `requires-python` = lowest supported Python (libraries: lowest consumer runtime, not preferred), tested in CI
- Deps in `[project.dependencies]` / `[dependency-groups]` (dev), no `requirements.txt`; custom indexes (e.g. PyTorch CUDA wheels) in `[tool.uv.sources]`
- Tests in `tests/` with pytest markers (`acceptance`, `contract`, `slow`, `fast`); branch coverage enforced via `pytest-cov` `fail_under`
- One central `BaseSettings` subclass (e.g. `src/<package>/settings.py`), typed with default or required; instantiate once at composition root (app/CLI entrypoint) and pass in (no `os.environ`/`os.getenv` or module singletons elsewhere)
- Secrets use `SecretStr`; invalid/missing config fails at startup. `twelve-factor` layering via `settings_customise_sources`: env > `config/<env>.toml` > `config/default.toml` > defaults (`.env` dev-only)

## When to use

Python data services, APIs, ML pipelines, CLI tools, and libraries needing fast resolution and reproducible envs (`uv` unifies venvs, deps, scripts).

## Artifact Impact

- TD: `pyproject.toml` layout, dependency-group conventions, branch-coverage floor, central `Settings` class + config-key contract (owner/source per key)

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Specify the minimum Python version from the deploy targets, not a preference: an application uses what its runtime runs (3.12+ when the runtime allows); a library uses the lowest Python any consumer runtime runs (for example, pip-resolved Databricks Apps run Python 3.11)
- Inventory the configuration the system needs (endpoints, credentials, feature flags) and which are secrets
- Identify whether the project is a library (published) or an application (not published)
- If ML/GPU dependencies exist, plan for `[tool.uv.sources]` with custom package indexes

## Design
- One `pyproject.toml` per project (or per package in a workspace)
- Library projects: use `hatchling` build backend with `uv-dynamic-versioning` for git-tag-based versions
- Application projects: `[tool.uv] package = false` (no build artifact needed)
- Organize source under `src/<package_name>/` layout
- Use `pydantic` v2 for data validation
- Centralize configuration in one `pydantic-settings` `BaseSettings` subclass; group related settings with nested models and an `env_nested_delimiter` / `env_prefix` rather than scattering reads
- Use `SecretStr` for credentials and `AnyUrl`/`PostgresDsn`-style types for endpoints; validate at startup so bad config fails fast
- Source precedence per `twelve-factor`, via `settings_customise_sources` returning `(init, env, file_secret, dotenv, toml_env, toml_default)` (two `TomlConfigSettingsSource` instances; `.env` dev only)
- `settings_customise_sources` reads `APP_ENV` via `os.environ.get` once, before constructing `toml_env`, to pick `config/<env>.toml`; that one read is the sanctioned exception to "no `os.environ`/`os.getenv` outside the settings module"
- Use `typer` + `rich` for CLI interfaces

## Implementation
- Create/sync environment: `uv sync` (creates `.venv` automatically)
- Run scripts: `uv run python ...` or `uv run pytest`
- Add dependencies: `uv add <pkg>` (not `pip install`)
- Add dev dependencies: `uv add --dev <pkg>` or to `[dependency-groups] dev`
- Read configuration only through the central `Settings` object, built once at the entrypoint and injected; never `os.getenv`
- Tests construct `Settings(...)` directly (or via `monkeypatch.setenv`) — never depend on a developer's `.env`
- Type annotations: all public functions and methods must have type annotations
- Avoid `Any` — fix types first; only when truly unavoidable may a targeted `# ty: ignore[rule] -- <reason and proven evidence>` remain, with a multi-word reason and evidence that the rule is inapplicable or faulty (never an unreasoned suppression; see `workflows/principles.md` §Make Intent Explicit)
- Use `TYPE_CHECKING` guard for import-only type imports

## Testing
- Framework: `pytest`
- Run: `uv run pytest`
- Property-based: `hypothesis` for data invariants and input space exploration
- Mocking: `pytest-mock` (not `unittest.mock` directly)
- Coverage: `pytest-cov` with branch coverage; set `fail_under` in `[tool.coverage.report]`
- Test markers: `acceptance`, `contract`, `slow`, `fast` — use `--strict-markers`
- Filter known third-party deprecation warnings in `[tool.pytest.ini_options] filterwarnings`

## Quality Gates (pre-commit / CI)
- `ruff check .` — lint
- `ruff format --check .` — format
- `ty check` — type check
- `uv run pytest --cov` — tests with coverage
- `pre-commit run --all-files` for the full gate
- Complexity, statement, and public-method ceilings, a file-size cap, and every ty rule at `error` severity (`[tool.ty.rules] all = "error"`) on application code, per `code-shape-ceilings` (strict defaults for new projects; ceilings only go down)
- Reject `os.environ`/`os.getenv` outside the settings module (ruff `TID251` banned-api on `os.getenv`/`os.environ`, ignored per-file for the settings module)

## Dependency Management
- `uv add <pkg>` / `uv add --dev <pkg>`
- Custom indexes: declare in `[tool.uv.sources]` and `[[tool.uv.index]]`
- Lock file: `uv.lock` committed
- Do not commit `.venv/` or use system Python
