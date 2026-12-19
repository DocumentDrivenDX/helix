#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Pin, check, and materialize the sources a HELIX document cites.

Usage:
    pin-sources.py pin <doc.md>                 write git:<commit> rev on unpinned links
    pin-sources.py pin <doc.md> --sha256        write sha256:<hex> of each source's current bytes instead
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
read is named and its `ddx.id` is not indexed.

Revisions are `git:<commit>` or `sha256:<hex>`. A sha256 pin names no commit,
so a rebase or squash merge does not orphan it; its content is the current
source or, once that changes, the first version in the source's git history
with the same hash. `pin` fills a blank rev in place, and replaces a `git:` rev whose commit is not
in the branch's history (after a rebase or squash) only when that commit's
content matches the source now; otherwise it reports the link as missing.

Exit codes: 0 ok, 1 a pinned source is missing or unresolvable, 2 usage or input error (the document's
own front matter cannot be read, or it is not inside a git repository).
"""
from __future__ import annotations

import hashlib
import posixpath
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("error: PyYAML is not available; run this script with `uv run --script`, or work by hand (workflows/references/without-scripts.md)", file=sys.stderr); sys.exit(2)

PIN_RE = re.compile(r"^(git:[0-9a-f]{7,40}|sha256:[0-9a-f]{64})$")  # as structured_blocks.PIN_RE
PIN_KINDS = {"informed_by", "evaluates", "supported_by"}
FM = re.compile(r"\A---\n(.*?\n)---\n", re.S)  # keeps the last line break, as YAML reads it


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


class BadFrontMatter(Exception):
    """Front matter that is not valid YAML, or whose top level, `ddx:` or `ddx.links` has the wrong shape."""


def read_ddx(text: str) -> tuple[str, dict]:
    """(text, `ddx:` mapping) of a Markdown file's text; `ddx:` absent or empty reads as {}."""
    parsed = text.replace("\r\n", "\n")  # parse CRLF as LF; callers keep the original bytes
    m = FM.match(parsed)
    if m is None and parsed.startswith("---\n"):
        raise BadFrontMatter("front matter has no closing `---` line")
    try:
        fm = (yaml.safe_load(m.group(1)) or {}) if m else {}
    except (yaml.YAMLError, ValueError, TypeError) as e:  # ValueError: e.g. `date: 2026-02-30`
        raise BadFrontMatter(f"front matter is not valid YAML ({type(e).__name__})") from e
    ddx = fm.get("ddx") if isinstance(fm, dict) else None
    if not isinstance(fm, dict) or not isinstance(ddx, (dict, type(None))):
        raise BadFrontMatter("front matter or its `ddx:` is not a mapping")
    ddx = ddx or {}
    if not isinstance(ddx.get("links", []), (list, type(None))):  # absent or empty `links:` is no links
        raise BadFrontMatter("`ddx.links` is not a list")
    return text, ddx


def repo_of(doc: Path) -> Path:
    return Path(git(doc.parent, "rev-parse", "--show-toplevel").strip())


def index(repo: Path) -> tuple[set[str], dict[str, str | None], list[str]]:
    """(tracked Markdown paths, ddx.id -> path, paths not indexed); an id two files declare maps to None."""
    tracked = {p for p in git(repo, "ls-files", "-z", "--", "*.md").split("\0") if p}
    ids: dict[str, str | None] = {}
    skipped: list[str] = []
    for rel in sorted(tracked):
        try:
            _, ddx = read_ddx((repo / rel).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, BadFrontMatter) as e:
            print(f"skipped   {rel}: its ddx.id is not indexed ({e or type(e).__name__})", file=sys.stderr)
            skipped.append(rel); continue
        if ddx.get("id"):
            ident = str(ddx["id"])
            ids[ident] = None if ident in ids else rel
    return tracked, ids, skipped


def declared_at(repo: Path, rev: str, skipped: list[str], ident: str) -> str | None:
    """The not-indexed file that declared `ident` as its ddx.id in its pinned content, so a source whose
    front matter broke after the pin is still found."""
    for rel in skipped if PIN_RE.match(rev) else []:
        blob = pinned_content(repo, rev, rel)
        try:
            if blob is not None and str(read_ddx(blob.decode("utf-8"))[1].get("id")) == ident:
                return rel
        except (UnicodeDecodeError, BadFrontMatter):
            continue
    return None


def path_shaped(ident: str) -> bool:
    return "/" in ident or ident.endswith(".md") or ".md#" in ident


def resolve(tracked: set[str], ids: dict[str, str | None], repo: Path, doc: Path, ident: str) -> str | None:
    """Repo-relative path for a link id. A path-shaped id names a tracked file, from the repository root
    first, then from the document; any other id is a ddx.id."""
    if not path_shaped(ident):
        return ids.get(ident)
    if posixpath.normpath(ident) in tracked:
        return posixpath.normpath(ident)
    try:
        rel = (doc.parent / ident).resolve().relative_to(repo).as_posix()
    except ValueError:
        return None
    return rel if rel in tracked else None


def links(ddx: dict) -> list[tuple[int, dict]]:
    """(position in ddx.links, link) for pinnable links; a legacy `target:` is read as `id:` when `id` is absent."""
    out = []
    for i, l in enumerate(ddx.get("links") or []):
        if isinstance(l, dict) and isinstance(l.get("kind"), str) and l["kind"] in PIN_KINDS:
            if "id" not in l and "target" in l:
                print(f"legacy    {l['target']}: uses `target:`; read as `id:`. Rename `target:` to `id:`", file=sys.stderr)
                l = {**l, "id": l["target"]}
            out.append((i, l))
    return out


def rev_slot(text: str, i: int) -> tuple[int, str, bool] | None:
    """(line number in text, prefix, replace) for the `rev:` line of the i-th ddx.links entry: its
    existing `rev:` line (the prefix keeps any `- ` before the key), or the line after the entry. None
    unless the entry is a block mapping whose values are written inside it (no alias) and, when the
    line goes after it, whose last value is a scalar ending on its own line."""
    m = FM.match(text)
    root = yaml.compose(m.group(1), Loader=yaml.SafeLoader)
    dkey, ddx = next(((k, v) for k, v in root.value if k.value == "ddx"), (None, None))  # None: from a merge key
    if ddx is None or ddx.start_mark.index < dkey.end_mark.index:  # missing, or `ddx:` is an alias
        return None
    key, seq = next(((k, v) for k, v in ddx.value if k.value == "links"), (None, None))
    if seq is None or seq.start_mark.index < key.end_mark.index:  # missing, or `links:` is an alias
        return None
    item = seq.value[i]
    if item.start_mark.index < seq.start_mark.index or sum(v is item for v in seq.value) > 1:
        return None  # the entry is an alias (`- *x`) of a node outside the list, or of another entry
    if not isinstance(item, yaml.MappingNode) or item.flow_style or not item.value:
        return None
    if any(v.start_mark.index < k.end_mark.index for k, v in item.value):  # an alias points elsewhere
        return None
    first_line = text[:m.start(1)].count("\n")
    for k, _ in item.value:
        if k.value == "rev":
            n = first_line + k.start_mark.line
            return n, text.splitlines(keepends=True)[n][:k.start_mark.column], True
    last = item.value[-1][1]
    if not isinstance(last, yaml.ScalarNode) or last.style not in (None, "'", '"'):
        return None
    return first_line + last.end_mark.line + 1, " " * item.value[0][0].start_mark.column, False


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def show(repo: Path, commit: str, rel: str) -> bytes | None:
    """The bytes of `rel` at `commit`, or None when that blob does not exist."""
    r = subprocess.run(["git", "-C", str(repo), "cat-file", "blob", f"{commit}:{rel}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def pinned_content(repo: Path, rev: str, rel: str) -> bytes | None:
    """The source's bytes at rev: the commit's blob, or for sha256 the current file or a version in its history."""
    if rev.startswith("git:"):
        return show(repo, rev[4:], rel)
    path = repo / rel
    current = path.read_bytes() if path.is_file() else None
    if current is not None and digest(current) == rev:
        return current
    for commit in git(repo, "--literal-pathspecs", "log", "--format=%H", "--", rel).split():
        blob = show(repo, commit, rel)
        if blob is not None and digest(blob) == rev:
            return blob
    return None


def main(argv: list[str]) -> int:
    by_hash = argv[1:2] == ["pin"] and argv[3:] == ["--sha256"]
    if len(argv) < 3 or argv[1] not in ("pin", "check", "materialize") \
            or (argv[1] == "materialize" and (len(argv) != 4 or argv[3].startswith("-"))) \
            or (argv[1] != "materialize" and len(argv) > 3 and not by_hash):
        print(__doc__, file=sys.stderr); return 2
    cmd, doc = argv[1], Path(argv[2]).resolve()
    try:
        text, ddx = read_ddx(doc.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, BadFrontMatter) as e:
        print(f"error: {doc}: {e}", file=sys.stderr); return 2
    try:
        repo = repo_of(doc)
    except subprocess.CalledProcessError:
        print(f"error: {doc}: not inside a git repository", file=sys.stderr); return 2
    tracked, ids, skipped = index(repo)
    status = 0
    edits: list[tuple[int, str, bool]] = []
    revs: dict[int, str] = {}
    written: dict[str, bytes] = {}
    for i, link in links(ddx):
        ident, rev = link.get("id") or "", str(link.get("rev") or "")
        if not isinstance(ident, str) or not ident:
            print(f"MISSING   links.{i}: has no string id"); status = 1; continue
        if link.get("graph"):
            print(f"external  {ident}: graph {link['graph']}; resolved by the runtime"); continue
        rel = resolve(tracked, ids, repo, doc, ident)
        if rel is None and not path_shaped(ident) and ident not in ids:
            rel = declared_at(repo, rev, skipped, ident)
        if rel is None and (path_shaped(ident) or ident in ids):
            why = "two tracked files declare this ddx.id" if ident in ids else "no tracked Markdown file at this path (a source outside this repository needs `graph:`)"
            print(f"MISSING   {ident}: {why}"); status = 1; continue
        if rel is None:
            print(f"external  {ident}: not in this repository; resolved by the runtime"); continue
        if rev and not PIN_RE.match(rev):
            print(f"MISSING   {ident}: rev {rev} is not git:<commit> or sha256:<64 hex>"); status = 1; continue
        if cmd == "pin":
            orphaned = rev.startswith("git:") and subprocess.run(  # gone, or left behind by a rebase or squash
                ["git", "-C", str(repo), "merge-base", "--is-ancestor", rev[4:], "HEAD"], capture_output=True).returncode != 0
            if rev and not orphaned:
                print(f"pinned    {ident} {rev}"); continue
            if not (repo / rel).is_file():
                print(f"MISSING   {ident}: {rel} is not in the working tree; restore it before pinning"); status = 1; continue
            if by_hash:
                new = digest((repo / rel).read_bytes())
            else:
                commit = git(repo, "--literal-pathspecs", "log", "-1", "--format=%H", "--", rel).strip()
                if not commit:
                    print(f"MISSING   {ident}: {rel} has no commit; commit it before pinning"); status = 1; continue
                new = f"git:{commit}"
            old = show(repo, rev[4:], rel) if orphaned else None
            if orphaned and (old is None or old != pinned_content(repo, new, rel)):
                why = "its commit is not in this clone (a shallow clone, or gone)" if old is None else "its content differs from the source now"
                print(f"MISSING   {ident}: {rev} is not in this branch's history and {why}; review the source and re-pin by hand"); status = 1; continue
            at = rev_slot(text, i)
            if at is None:
                print(f"MISSING   {ident}: cannot place rev safely (flow form, alias, or a nested last value); add rev by hand"); status = 1; continue
            edits.append((at[0], f"{at[1]}rev: {new}\n", at[2]))
            revs[i] = new
            print(f"pinned    {ident} {new}" + (f" (replaces {rev}, whose commit is not in this branch's history; same content)" if orphaned else ""))
            if git(repo, "--literal-pathspecs", "status", "--porcelain", "--", rel).strip():
                held = "the hash includes them" if by_hash else "they are not in the pin"
                print(f"note      {ident}: {rel} has uncommitted changes; {held}")
        else:
            if not rev:
                print(f"UNPINNED  {ident}"); status = 1; continue
            blob = pinned_content(repo, rev, rel)
            if blob is None:
                print(f"MISSING   {ident}: {rel} not found at {rev}"); status = 1; continue
            current = (repo / rel).read_bytes() if (repo / rel).exists() else None
            drift = "unchanged" if current == blob else "source has changed since the pin (this document keeps its pinned content)"
            if rev.startswith("git:") and subprocess.run(
                    ["git", "-C", str(repo), "merge-base", "--is-ancestor", rev[4:], "HEAD"], capture_output=True).returncode != 0:
                drift += "; its commit is not in this branch's history, so a fresh clone may not have it (re-pin with `pin`)"
            print(f"ok        {ident} {rev}: {drift}")
            if cmd == "materialize":
                if written.setdefault(rel, blob) != blob:
                    print(f"MISSING   {ident}: another link pins a different revision of {rel}; materialize one at a time"); status = 1; continue
                out = Path(argv[3]) / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(blob)
    if len({(n, r) for n, _, r in edits}) < len(edits):  # two links resolve to one place
        print("MISSING   two links would get a rev on the same line; nothing written, add rev by hand"); return 1
    if edits:
        lines = text.splitlines(keepends=True)
        for n, line, replace in sorted(edits, key=lambda e: (e[0], e[2]), reverse=True):  # replace, then insert above
            lines[n:n + replace] = [line]
        new = "".join(lines)
        if not placed(text, new, revs, sum(1 for e in edits if not e[2])):
            print("MISSING   could not place every rev safely; nothing written, add rev by hand"); return 1
        doc.write_text(new, encoding="utf-8")
    return status


def placed(old: str, new: str, revs: dict[int, str], added: int) -> bool:
    """True when `new` parses to `old` with exactly the given ddx.links revs set, and `added` more `rev:` keys."""
    try:
        before, after = (yaml.safe_load(FM.match(t).group(1)) for t in (old, new))
    except (yaml.YAMLError, ValueError, TypeError, AttributeError):
        return False
    for i, rev in revs.items():
        before["ddx"]["links"][i]["rev"] = rev
    keys = sum(1 for _ in re.finditer(r"^\s*(?:- )?rev:", FM.match(new).group(1), re.M))
    return before == after and keys == sum(1 for _ in re.finditer(r"^\s*(?:- )?rev:", FM.match(old).group(1), re.M)) + added


if __name__ == "__main__":
    sys.exit(main(sys.argv))
