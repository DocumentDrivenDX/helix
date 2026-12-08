# Concern: Python + uv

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
