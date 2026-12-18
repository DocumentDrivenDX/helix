#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Pin, check, and materialize the sources a HELIX document cites.

Usage:
    pin-sources.py pin <doc.md>                 write git:<commit> rev on unpinned links
    pin-sources.py check <doc.md>               verify every pinned rev resolves; report drift
    pin-sources.py materialize <doc.md> <dir>   write each pinned source as it was at its rev

Pinned links are `ddx.links` mappings `{id, kind, rev}` whose kind is
informed_by, evaluates, or supported_by (a legacy `target:` key is read as `id:`
when `id` is absent). A path-shaped id (it contains `/` or ends in `.md`) names a
tracked Markdown file, from the repository root or relative to the document; any
other id is the `ddx.id` of a tracked Markdown file. A link with a `graph:` key,
or a plain id no tracked file declares, belongs to another graph and is resolved
by the runtime (reported, never failed). A path that matches no tracked file, or
an id two files declare, is missing. A tracked file whose front matter cannot be
read is named and its `ddx.id` is not indexed. Revisions are `git:<commit>`
(content is recoverable) or `sha256:<hex>` (content is verifiable only).

Exit codes: 0 ok, 1 a pinned source is missing or unresolvable, 2 usage error.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("error: PyYAML is not available; run this script with `uv run --script`, or work by hand (workflows/references/without-scripts.md)", file=sys.stderr); sys.exit(2)

PIN_KINDS = {"informed_by", "evaluates", "supported_by"}
FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


class BadFrontMatter(Exception):
    """Front matter that is not valid YAML, or whose top level, `ddx:` or `ddx.links` has the wrong shape."""


def read_ddx(path: Path) -> tuple[str, dict]:
    """(text, `ddx:` mapping) of a Markdown file; `ddx:` absent or empty reads as {}."""
    text = path.read_text(encoding="utf-8")
    m = FM.match(text)
    try:
        fm = (yaml.safe_load(m.group(1)) or {}) if m else {}
    except (yaml.YAMLError, ValueError, TypeError) as e:  # ValueError: e.g. `date: 2026-02-30`
        raise BadFrontMatter(f"front matter is not valid YAML ({type(e).__name__})") from e
    ddx = fm.get("ddx") if isinstance(fm, dict) else None
    if not isinstance(fm, dict) or not isinstance(ddx, (dict, type(None))):
        raise BadFrontMatter("front matter or its `ddx:` is not a mapping")
    ddx = ddx or {}
    if not isinstance(ddx.get("links") or [], list):
        raise BadFrontMatter("`ddx.links` is not a list")
    return text, ddx


def repo_of(doc: Path) -> Path:
    return Path(git(doc.parent, "rev-parse", "--show-toplevel").strip())


def index(repo: Path) -> tuple[set[str], dict[str, str | None]]:
    """(tracked Markdown paths, ddx.id -> path); an id two files declare maps to None."""
    tracked = {p for p in git(repo, "ls-files", "-z", "--", "*.md").split("\0") if p}
    ids: dict[str, str | None] = {}
    for rel in sorted(tracked):
        try:
            _, ddx = read_ddx(repo / rel)
        except (OSError, UnicodeDecodeError, BadFrontMatter) as e:
            print(f"skipped   {rel}: its ddx.id is not indexed ({e or type(e).__name__})", file=sys.stderr); continue
        if ddx.get("id"):
            ident = str(ddx["id"])
            ids[ident] = None if ident in ids else rel
    return tracked, ids


def path_shaped(ident: str) -> bool:
    return "/" in ident or ident.endswith(".md")


def resolve(tracked: set[str], ids: dict[str, str | None], repo: Path, doc: Path, ident: str) -> str | None:
    """Repo-relative path for a link id. A path-shaped id names a tracked file, from the repository root
    or the document; any other id is a ddx.id."""
    if not path_shaped(ident):
        return ids.get(ident)
    if ident in tracked:
        return ident
    try:
        rel = (doc.parent / ident).resolve().relative_to(repo).as_posix()
    except ValueError:
        return None
    return rel if rel in tracked else None


def links(ddx: dict) -> list[tuple[int, dict]]:
    """(position in ddx.links, link) for pinnable links; a legacy `target:` is read as `id:` when `id` is absent."""
    out = []
    for i, l in enumerate(ddx.get("links") or []):
        if isinstance(l, dict) and l.get("kind") in PIN_KINDS:
            if "id" not in l and "target" in l:
                print(f"legacy    {l['target']}: uses `target:`; read as `id:`. Rename `target:` to `id:`", file=sys.stderr)
                l = {**l, "id": l["target"]}
            out.append((i, l))
    return out


def rev_line(text: str, i: int) -> tuple[int, str] | None:
    """(line number in text, indent) after which `rev:` goes for the i-th ddx.links entry; None unless
    that entry is a block mapping."""
    m = FM.match(text)
    root = yaml.compose(m.group(1), Loader=yaml.SafeLoader)
    ddx = next(v for k, v in root.value if k.value == "ddx")
    seq = next(v for k, v in ddx.value if k.value == "links")
    item = seq.value[i]
    if not isinstance(item, yaml.MappingNode) or item.flow_style or not item.value:
        return None
    end = item.value[-1][1].end_mark
    first_line = text[:m.start(1)].count("\n")
    return first_line + end.line + (1 if end.column else 0), " " * item.value[0][0].start_mark.column


def pinned_content(repo: Path, rev: str, rel: str) -> bytes | None:
    if rev.startswith("git:"):
        r = subprocess.run(["git", "-C", str(repo), "show", f"{rev[4:]}:{rel}"], capture_output=True)
        return r.stdout if r.returncode == 0 else None
    return None


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] not in ("pin", "check", "materialize") or (argv[1] == "materialize" and len(argv) != 4):
        print(__doc__, file=sys.stderr); return 2
    cmd, doc = argv[1], Path(argv[2]).resolve()
    try:
        text, ddx = read_ddx(doc)
    except (OSError, UnicodeDecodeError, BadFrontMatter) as e:
        print(f"error: {doc}: {e}", file=sys.stderr); return 2
    repo = repo_of(doc)
    tracked, ids = index(repo)
    status = 0
    inserts: list[tuple[int, str]] = []
    for i, link in links(ddx):
        ident, rev = str(link.get("id") or ""), str(link.get("rev") or "")
        if not ident:
            print(f"MISSING   links.{i}: has no id"); status = 1; continue
        rel = None if link.get("graph") else resolve(tracked, ids, repo, doc, ident)
        if rel is None and not link.get("graph") and (path_shaped(ident) or ident in ids):
            why = "two tracked files declare this ddx.id" if ident in ids else "no tracked Markdown file at this path"
            print(f"MISSING   {ident}: {why}"); status = 1; continue
        if rel is None:
            where = f"graph {link['graph']}" if link.get("graph") else "not in this repository"
            print(f"external  {ident}: {where}; resolved by the runtime")
            continue
        if cmd == "pin":
            if rev:
                print(f"pinned    {ident} {rev}"); continue
            commit = git(repo, "log", "-1", "--format=%H", "--", rel).strip()
            if not commit:
                print(f"MISSING   {ident}: {rel} has no commit; commit it before pinning"); status = 1; continue
            at = rev_line(text, i)
            if at is None:
                print(f"MISSING   {ident}: link not in multi-line form; add rev by hand"); status = 1; continue
            inserts.append((at[0], f"{at[1]}rev: git:{commit}\n"))
            print(f"pinned    {ident} git:{commit}")
            if git(repo, "status", "--porcelain", "--", rel).strip():
                print(f"note      {ident}: {rel} has uncommitted changes; they are not in the pin")
        else:
            if not rev:
                print(f"UNPINNED  {ident}"); status = 1; continue
            blob = pinned_content(repo, rev, rel)
            if rev.startswith("git:") and blob is None:
                print(f"MISSING   {ident}: {rel} not found at {rev}"); status = 1; continue
            current = (repo / rel).read_bytes() if (repo / rel).exists() else None
            drift = "source has changed since the pin (this document keeps its pinned content)" if blob is not None and current != blob else "unchanged"
            print(f"ok        {ident} {rev}: {drift}")
            if cmd == "materialize" and blob is not None:
                out = Path(argv[3]) / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(blob)
    if inserts:
        lines = text.splitlines(keepends=True)
        for n, line in sorted(inserts, reverse=True):
            lines.insert(n, line)
        doc.write_text("".join(lines), encoding="utf-8")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
