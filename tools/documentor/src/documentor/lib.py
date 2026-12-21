"""What every documentor command shares: the page header, root and catalog resolution, the project's
configuration, the files git tracks, and the plan of pages the configuration implies.

The catalog is package data under `documentor/catalog/`: `helix/` is copied from the HELIX
repository's `workflows/` (the audiences and the voice profiles are HELIX's), the rest is documentor's own (traits,
themes, the CI template). A project adds to it from `.helix.yml`: `publish.traits_dir` for its own
traits, `publish.pages` for its own pages, `publish.delegate` and `publish.existing` for pages it
already has.
"""

from __future__ import annotations

import fnmatch
import functools
import os
import posixpath
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

HEADER = re.compile(r"^<!-- helix:publish ((?:\w+=\S+ ?)+)-->$", re.M)
SOURCE = re.compile(r"^<!-- helix:source (\S+?)(?: sha256:([0-9a-f]+|-))? -->$", re.M)
CREATES = re.compile(r"^<!-- helix:creates (\S+) -->$", re.M)
GAP = re.compile(r"^<!-- helix:gap (\S+) -->$", re.M)  # a HELIX artifact the page was written without
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
KINDS = ("tutorial", "how-to", "reference", "explanation")  # Diátaxis
SCHEMA = 1  # the `publish.schema` this version reads
# Directories that never hold a source: build output, vendored code, tool state. (Not `resources`
# or `public`: a Databricks bundle keeps its jobs under resources/.)
SKIP = {".git", ".ddx", ".claude", "node_modules", ".venv", "venv", "dist", "build", ".helix",
        "__pycache__", ".tox", "site-packages", ".terraform"}


# --- catalog and root -----------------------------------------------------------------------------

def catalog() -> Path:
    """The package's catalog directory (audiences, voice, traits, themes, CI template)."""
    return Path(str(resources.files("documentor") / "catalog"))


_CATALOG_OVERRIDE: Path | None = None


def set_catalog(path: str | Path | None) -> None:
    """Use this directory, laid out like HELIX's `workflows/`, as the HELIX half of the catalog."""
    global _CATALOG_OVERRIDE
    _CATALOG_OVERRIDE = Path(path).resolve() if path else None


def _is_helix_catalog(path: Path) -> bool:
    return (path / "voice.yml").is_file() and (path / "publish" / "audiences").is_dir()


def helix_catalog() -> Path:
    """The HELIX half of the catalog (audiences, voice, the writing pass, deliverables), laid out like
    `workflows/`: `--catalog` or `DOCUMENTOR_CATALOG` when given; else the HELIX checkout this tool
    sits in, read live; else the copy packaged with the tool (`scripts/sync_references.py --subset
    documentor` writes it, from the same tree, at the same release)."""
    import os

    for given in (_CATALOG_OVERRIDE, os.environ.get("DOCUMENTOR_CATALOG")):
        if given:
            path = Path(given).resolve()
            if not _is_helix_catalog(path):
                raise SystemExit(f"documentor: {path} is not a HELIX catalog (no voice.yml and publish/audiences)")
            return path
    for parent in Path(__file__).resolve().parents:
        if _is_helix_catalog(parent / "workflows"):
            return parent / "workflows"
    return catalog() / "helix"


def helix_version() -> str:
    """Which HELIX catalog this run reads: a path when live or given, else the copy packaged with
    this release (documentor is released with HELIX, at the same version)."""
    from documentor import __version__

    source = helix_catalog()
    if source != catalog() / "helix":
        return f"live {source}"
    return f"packaged {__version__}"


def find_root(start: Path) -> Path:
    """The project root: the nearest directory above `start` with a `.helix.yml`, else with `.git`."""
    start = start.resolve()
    chain = [start, *start.parents]
    for parent in chain:
        if (parent / ".helix.yml").is_file():
            return parent
    for parent in chain:
        if (parent / ".git").exists():
            return parent
    return start


def _within(path: Path, base: Path) -> bool:
    """Whether `path` is `base` or lies inside it, by file identity: a case-insensitive filesystem
    reaches one directory under several spellings."""
    def same(candidate: Path) -> bool:
        if candidate == base:
            return True
        try:
            return os.path.samefile(candidate, base)
        except (FileNotFoundError, NotADirectoryError):
            return False

    return any(same(candidate) for candidate in (path, *path.parents))


def git_boundary(root: Path) -> Path:
    """The git repository holding `root` (the nearest directory at or above it with `.git`), else
    `root`: a subproject may share files with the rest of its repository."""
    root = root.resolve()
    return next((p for p in (root, *root.parents) if (p / ".git").exists()), root)


def _gitdir_pointer(path: Path, prefix: str = "gitdir:") -> Path | None:
    """The directory a git pointer file names (`.git`'s `gitdir:` line, or `commondir`)."""
    try:
        with path.open(encoding="utf-8", errors="replace") as handle:
            line = handle.readline(4096).strip()
    except OSError:
        return None
    if not line.startswith(prefix):
        return None
    target = line[len(prefix):].strip()
    return (path.parent / target).resolve() if target else None


@functools.lru_cache(maxsize=None)
def git_directories(boundary: Path) -> tuple[Path, ...]:
    """Git metadata kept under another name: what a `.git` file or symlink anywhere in the tree at
    `boundary` points to, and its `commondir`. Read once per boundary in a run."""
    found: list[Path] = []
    for here, folders, files in os.walk(boundary):
        for name in (".git",):
            entry = Path(here) / name
            target = None
            if name in files:
                target = _gitdir_pointer(entry)
            if entry.is_symlink():
                target = target or entry.resolve()
            if target is not None:
                found.append(target)
                common = _gitdir_pointer(target / "commondir", "") if (target / "commondir").is_file() else None
                if common is not None:
                    found.append(common)
        folders[:] = [f for f in folders if f != ".git"]
    return tuple(found)


def contained(root: Path, path: Path, what: str, granted: tuple[Path, ...] = ()) -> Path:
    """`path` resolved, when a command may read, write, or delete what it names: inside the git
    repository holding `root` (or holding a directory the operator named, `granted`), and not git
    metadata, whether under `.git` or in a directory a `gitdir:` file points to. Raises ValueError
    otherwise."""
    resolved = path.resolve()
    for base in (root, *granted):
        boundary = git_boundary(base)
        if not _within(resolved, boundary):
            continue
        below = [p.lower() for p in resolved.parts[len(boundary.parts):]]
        if ".git" in below or any(_within(resolved, g) for g in git_directories(boundary)):
            break
        return resolved
    raise ValueError(f"{what} is not inside the repository or is under .git, refused: {path} -> {resolved}")


def is_contained(root: Path, path: Path, granted: tuple[Path, ...] = ()) -> bool:
    """For scans, which leave out what they may not read rather than stop."""
    try:
        contained(root, path, "file", granted)
    except ValueError:
        return False
    return True


def operator_grant(root: Path, path: Path | None) -> tuple[Path, ...]:
    """What a path the operator typed grants: itself, when it is spelled outside the project. A path
    spelled inside the project grants nothing, so a symlink there cannot lead out."""
    if path is None:
        return ()
    spelled = Path(os.path.abspath(path))
    if any(spelled.is_relative_to(base) for base in (Path(os.path.abspath(root)), root.resolve())):
        return ()
    return (spelled.resolve(),)


def project_of(path: Path) -> Path:
    """The project a file is spelled in, without following symlinks: the nearest directory above it
    with `.helix.yml` or `.git`, else its own directory."""
    spelled = Path(os.path.abspath(path))
    for marker in (".helix.yml", ".git"):
        for parent in spelled.parents:
            if (parent / marker).exists():
                return parent
    return spelled.parent


def read_text(root: Path, path: Path, what: str = "project file", granted: tuple[Path, ...] = (),
              errors: str = "strict") -> str:
    return contained(root, path, what, granted).read_text(encoding="utf-8", errors=errors)


def read_bytes(root: Path, path: Path, what: str = "project file", granted: tuple[Path, ...] = ()) -> bytes:
    return contained(root, path, what, granted).read_bytes()


def write_bytes(root: Path, path: Path, data: bytes, what: str = "output", granted: tuple[Path, ...] = ()) -> None:
    target = contained(root, path, what, granted)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def write_text(root: Path, path: Path, text: str, what: str = "output", granted: tuple[Path, ...] = ()) -> None:
    target = contained(root, path, what, granted)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def make_dirs(root: Path, path: Path, what: str = "output directory", granted: tuple[Path, ...] = ()) -> None:
    contained(root, path, what, granted).mkdir(parents=True, exist_ok=True)


def copy_file(root: Path, source: Path, destination: Path, what: str = "file",
              granted: tuple[Path, ...] = (), source_root: Path | None = None) -> None:
    """Copy a file whose source and destination are both checked."""
    origin = contained(source_root or root, source, what)
    target = contained(root, destination, f"{what} destination", granted)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origin, target)


def remove_file(root: Path, path: Path, what: str = "output", granted: tuple[Path, ...] = ()) -> None:
    """Unlink `path` itself, once the directory holding it is checked."""
    contained(root, path.parent, what, granted)
    path.unlink()


def wipe(root: Path, path: Path, what: str = "output directory", granted: tuple[Path, ...] = ()) -> None:
    """Delete a directory a command rebuilds: a contained one, never the project or above it."""
    resolved = contained(root, path, what, granted)
    if _within(root.resolve(), resolved):
        raise ValueError(f"refusing to delete the {what}, which holds the project: {path} -> {resolved}")
    if path.exists():
        shutil.rmtree(path)


def check_tree(root: Path, path: Path, what: str, granted: tuple[Path, ...] = (), skip_git: bool = True) -> None:
    """Check a directory and everything in it, following symlinked folders as an outside tool
    (mkdocs, a renderer) that reads or writes it would."""
    stack, seen = [path], set()
    while stack:
        here = stack.pop()
        real = contained(root, here, what, granted)
        if real in seen or not real.is_dir():
            continue
        seen.add(real)
        for entry in real.iterdir():
            if skip_git and entry.name == ".git":
                continue
            if entry.is_dir():
                stack.append(entry)
            else:
                contained(root, entry, what, granted)


def safe_publish_dest(repo_root: Path, dest: Path, *protected: Path, allowed: tuple[Path, ...] = ()) -> Path:
    """The destination a command may wipe and rebuild (the record's section): it must resolve
    strictly inside the repository root — never the repository root itself, one of its parents, or
    somewhere outside the checkout — unless it falls under one of the explicitly granted bases (a
    site content root configured outside the checkout), and it must never touch any protected root
    (each flow's source tree, the repository's git metadata): not equal to one, containing one, or
    sitting inside one. Raises ValueError otherwise."""
    root = repo_root.resolve()
    resolved = dest.resolve()
    if _within(root, resolved):
        raise ValueError(f"refusing to publish over {resolved}: it is the repository root ({root}) or an ancestor of it")
    granted = any(_within(resolved, Path(base).resolve()) for base in allowed)
    if not _within(resolved, root) and not granted:
        raise ValueError(f"refusing to publish outside the repository: {resolved} is not under {root}")
    for shield in protected:
        guarded = shield.resolve()
        if _within(guarded, resolved) or _within(resolved, guarded):
            raise ValueError(f"refusing to publish at {resolved}: it is at, inside, or around the protected {guarded}")
    return resolved


# --- configuration ------------------------------------------------------------------------------------

def have_yaml() -> bool:
    try:
        import yaml  # noqa: F401
    except ImportError:
        return False
    return True


def load_yaml(path: Path, root: Path | None = None):
    """The file's YAML; {} when the file is missing; None when PyYAML is not installed. A file that
    is the project's (`root` given) must be contained."""
    try:
        import yaml
    except ImportError:
        return None
    if not path.is_file():
        return {}
    if root is not None:
        path = contained(root, path, "project file")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def config_of(root: Path) -> dict:
    return load_yaml(root / ".helix.yml", root) or {}


def helix_root(config: dict) -> str:
    return ((config.get("flows") or [{}])[0].get("root") or "docs/helix").rstrip("/")


def flow_roots(config: dict) -> list[str]:
    """The root of every flow the project declares; the first is `helix_root`."""
    others = [flow["root"].rstrip("/") for flow in (config.get("flows") or [])[1:] if flow.get("root")]
    return [helix_root(config), *others]


def publish_out(config: dict) -> str:
    """Where pages are written: `publish.out`, else `guide` beside the HELIX root."""
    publish = config.get("publish") or {}
    if publish.get("out"):
        return str(publish["out"]).rstrip("/")
    parent = posixpath.dirname(helix_root(config))
    return posixpath.join(parent, "guide") if parent else "guide"


def audiences(config: dict) -> list[str]:
    """The readers the project publishes for (`publish.audiences`; `publish.flows` is the old name)."""
    publish = config.get("publish") or {}
    return list(publish.get("audiences") or publish.get("flows") or [])


def expand(pattern: str, config: dict) -> str:
    return pattern.replace("{helix}", helix_root(config))


# --- the repository's files ---------------------------------------------------------------------

INCIDENTAL_DIRS = {"test", "tests", "__tests__", "testdata", "test_data", "e2e", "fixture", "fixtures",
                   "example", "examples", "sample", "samples", "demo", "demos"}


def incidental(path: str) -> bool:
    """A test, fixture, or example: it shows what the repository can do, not what it is. A
    directory counts by its whole name (`tests/`, `examples/`, `e2e/`, a `*_test` or `test_*`
    package), never by a substring, so `03-test/` or `test-plan/` is not incidental."""
    for part in path.split("/")[:-1]:
        name = part.lower()
        if name in INCIDENTAL_DIRS or name.startswith(("test_", "tests_", "e2e")) or name.endswith(("_test", "_tests", "-e2e")):
            return True
    return False


def repository_files(root: Path) -> list[str]:
    """The files git tracks, else every file under the root, skipping build and vendor trees."""
    tracked = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True)
    if tracked.returncode == 0 and tracked.stdout.strip():
        return sorted(line for line in tracked.stdout.splitlines()
                      if not SKIP & set(line.split("/")) and (root / line).is_file()
                      and is_contained(root, root / line))
    found: list[str] = []
    stack = [root]
    while stack:
        here = stack.pop()
        for entry in here.iterdir():
            if entry.is_dir():
                if entry.name not in SKIP and not entry.is_symlink():
                    stack.append(entry)
            elif entry.is_file() and is_contained(root, entry):
                found.append(entry.relative_to(root).as_posix())
    return sorted(found)


def matching(files: list[str], pattern: str) -> list[str]:
    """Files a glob matches; `**/` matches any depth, including none."""
    if pattern.startswith("**/"):
        tail = pattern[3:]
        return [f for f in files if fnmatch.fnmatch(f, tail) or fnmatch.fnmatch(f, "*/" + tail)]
    if "**" in pattern:
        return [f for f in files if fnmatch.fnmatch(f, pattern)]
    return [f for f in files if fnmatch.fnmatch(f, pattern) and f.count("/") == pattern.count("/")]


# --- audiences and traits ---------------------------------------------------------------------------

def load_audience(audience_id: str) -> dict:
    # The id comes from the project: it must name a file of the catalog.
    return load_yaml(helix_catalog() / "publish" / "audiences" / f"{audience_id}.yml", helix_catalog()) or {}


def trait_dirs(config: dict, root: Path | None) -> list[Path]:
    """The catalog's traits, then the project's own (`publish.traits_dir`, default `.helix/traits`)."""
    dirs = [catalog() / "traits"]
    if root is not None:
        local = root / ((config.get("publish") or {}).get("traits_dir") or ".helix/traits")
        if local.is_dir():
            dirs.append(local)
    return dirs


def load_traits(config: dict, root: Path | None, ids: list[str] | None = None) -> list[dict]:
    """Every trait by id, a project trait replacing a catalog trait of the same id; `ids` selects."""
    found: dict[str, dict] = {}
    dirs_catalog = catalog() / "traits"
    for directory in trait_dirs(config, root):
        own = root if root is not None and directory != dirs_catalog else None
        if own is not None:
            contained(own, directory, "traits directory")
        for path in sorted(directory.glob("*.yml")):
            data = load_yaml(path, own) or {}
            if "id" in data:
                found[data["id"]] = data
    if ids is None:
        return list(found.values())
    missing = [i for i in ids if i not in found]
    if missing:
        raise KeyError(f"unknown trait(s) in .helix.yml publish.traits: {', '.join(missing)}")
    return [found[i] for i in ids]


def significant() -> list[str]:
    return list((load_yaml(catalog() / "traits" / "significant.yml") or {}).get("files") or [])


def watches(config: dict, root: Path) -> list[tuple[str, str]]:
    """(who watches, glob) for the audiences, the traits, and the project (`publish.watch`)."""
    publish = config.get("publish") or {}
    found = []
    for audience_id in audiences(config):
        found += [(f"the {audience_id} audience", expand(p, config)) for p in load_audience(audience_id).get("watch") or []]
    for trait in load_traits(config, root, publish.get("traits") or []):
        found += [(f"the {trait['id']} trait", expand(p, config)) for p in trait.get("watch") or []]
    found += [("the project", expand(p, config)) for p in publish.get("watch") or []]
    return found


# --- the plan ------------------------------------------------------------------------------------------

@dataclass
class PagePlan:
    audience: str
    id: str
    title: str
    kind: str
    work: str  # generated | written | delegated | existing
    path: str  # relative to the root
    task: str = ""
    generator: str = ""  # a packaged generator's id
    command: str = ""  # a repository-owned generator: a command run from the root
    sources: list = field(default_factory=list)  # source hints (written) or globs (command)
    tool: str = ""
    build: str = ""
    covers: str = ""
    url: str = ""
    entry: dict = field(default_factory=dict)

    @property
    def key(self) -> str:
        return f"{self.audience}/{self.id}"


def _strip(page: dict) -> dict:
    return {k: v for k, v in page.items() if k not in ("audience", "flow")}


def resolved_delegates(config: dict, root: Path) -> dict[str, dict]:
    """Resolve trait collisions and project overrides for planning and rendering."""
    publish = config.get("publish") or {}
    traits = load_traits(config, root, publish.get("traits") or [])
    delegated = {d["page"]: d for t in traits for d in t.get("delegates") or []}
    if {"umf-tablespec", "tablespec-pipeline"} <= set(publish.get("traits") or []) and "data/tables" in delegated:
        delegated["data/pipeline-tables"] = delegated.pop("data/tables")
    delegated.update(publish.get("delegate") or {})
    return delegated


def plan(config: dict, root: Path) -> list[PagePlan]:
    """The guide's pages: each audience's pages, replaced or joined by the traits' and the
    project's, with the project's delegated and existing pages marked."""
    publish = config.get("publish") or {}
    out = publish_out(config)
    traits = load_traits(config, root, publish.get("traits") or [])
    delegated = resolved_delegates(config, root)
    existing = publish.get("existing") or {}
    skipped = set(publish.get("skip") or [])
    files = None
    pages: list[PagePlan] = []
    for audience_id in audiences(config):
        audience = load_audience(audience_id)
        if audience_id == "data" and publish.get("data_mode") == "operational":
            audience = load_yaml(helix_catalog() / "publish" / "audiences" / "data-operational.yml")
        extra = [_strip(p) for t in traits for p in t.get("pages") or []
                 if p.get("audience", p.get("flow")) == audience_id]
        extra += list((publish.get("pages") or {}).get(audience_id) or [])
        replacing = {e["id"]: e for e in extra}
        entries = [replacing.pop(e["id"], e) for e in audience.get("pages") or []] + list(replacing.values())
        own = existing.get(audience_id) or []
        mapped = own if isinstance(own, dict) else {}
        for entry in entries:
            if f"{audience_id}/{entry['id']}" in skipped:
                continue
            if entry["id"] in mapped:
                # The project's own page stands in for this audience page, adopted unchanged.
                pages.append(PagePlan(audience_id, entry["id"], entry.get("title", entry["id"]), entry.get("kind", ""),
                                      "existing", mapped[entry["id"]], entry.get("task", ""), entry=entry))
                continue
            generated = entry.get("generated")
            page = PagePlan(audience_id, entry["id"], entry.get("title", entry["id"]), entry.get("kind", ""),
                            "generated" if generated else "written", f"{out}/{audience_id}/{entry['id']}.md",
                            entry.get("task", ""), entry=entry)
            if isinstance(generated, dict):
                page.command = str(generated.get("command") or "")
                page.sources = list(generated.get("sources") or [])
            elif generated:
                page.generator = str(generated)
            else:
                page.sources = [s if isinstance(s, str) else next(iter(s.values()), "")
                                for s in entry.get("sources") or []]
            delegate = delegated.get(page.key)
            if delegate:
                page.work = "delegated"
                page.tool, page.build = delegate.get("tool", ""), delegate.get("build", "")
                page.covers, page.url = delegate.get("covers", ""), delegate.get("url", "")
            pages.append(page)
        planned = {p.id for p in pages if p.audience == audience_id}
        for key, delegate in delegated.items():
            part, _, page_id = key.partition("/")
            if part == audience_id and page_id not in planned and key not in skipped:
                # A delegated page the audience does not define: the project's own reference, linked.
                pages.append(PagePlan(audience_id, page_id, page_id.replace("-", " ").capitalize(), "reference", "delegated",
                                      f"{out}/{audience_id}/{page_id}.md", tool=delegate.get("tool", ""),
                                      build=delegate.get("build", ""), covers=delegate.get("covers", ""), url=delegate.get("url", "")))
                planned.add(page_id)
        for page_id, path in mapped.items():
            if page_id not in planned:  # a project page of its own, not standing in for an audience page
                pages.append(PagePlan(audience_id, page_id, page_id.replace("-", " ").replace("_", " ").capitalize(),
                                      "", "existing", path))
        for pattern in (own if isinstance(own, list) else []):
            files = repository_files(root) if files is None else files
            for rel in matching(files, expand(pattern, config)):
                stem = Path(rel).stem
                if any(p.audience == audience_id and p.id == stem for p in pages):
                    continue
                pages.append(PagePlan(audience_id, stem, stem.replace("-", " ").replace("_", " ").capitalize(),
                                      "", "existing", rel))
    return pages
