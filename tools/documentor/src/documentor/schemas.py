"""Publish explicitly referenced design schemas through the UMF schema browser.

Sources stay byte-for-byte intact. This module validates publication metadata and
transport, not native schema semantics or instance conformance.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import posixpath
import sys
from pathlib import Path
from urllib.parse import urlencode

import yaml

from documentor.lib import (
    config_of, contained, find_root, helix_root, make_dirs, operator_grant, publish_out, plan,
    read_bytes, read_text, remove_file, write_bytes,
)
from documentor.record import split_frontmatter

BROWSER_VERSION = "2.0.0"
FORMATS = {"umf", "json-schema", "tablespec", "artifact-collection"}
OWNER = "documentor.schemas/1"
INDEX_MARKER = "<!-- documentor:schemas -->"


def local(root: Path, raw: str) -> Path:
    """References are repository-relative, including after symlink resolution."""
    path = contained(root, root / raw, f"schema path {raw}")
    if Path(raw).is_absolute() or not path.is_relative_to(root.resolve()):
        raise ValueError(f"schema path must stay inside the repository: {raw}")
    return path


def source(root: Path, raw: str) -> Path:
    """A file the project reads: relative, and inside its git repository after symlink resolution."""
    if Path(raw).is_absolute():
        raise ValueError(f"schema path must stay inside the repository: {raw}")
    return contained(root, root / raw, f"schema path {raw}")


def references(page: Path, root: Path) -> list[dict]:
    front, _ = split_frontmatter(read_text(root, page, "page"))
    try:
        data = yaml.safe_load(front) or {}
    except yaml.YAMLError as error:
        raise ValueError(f"{page}: invalid schema-reference frontmatter: {error}") from error
    metadata = (data.get("ddx") or {}) if isinstance(data, dict) else {}
    refs = metadata.get("schemas", []) if isinstance(metadata, dict) else []
    if not isinstance(refs, list):
        raise ValueError(f"{page}: ddx.schemas must be a list")
    checked = []
    for ref in refs:
        if not isinstance(ref, dict):
            raise ValueError(f"{page}: each schema reference must be a mapping")
        for key in ("id", "title", "version", "path", "schemaFormat"):
            if not isinstance(ref.get(key), str) or not ref[key].strip():
                raise ValueError(f"{page}: schema reference needs a nonempty string {key}")
        if ref["schemaFormat"] not in FORMATS:
            raise ValueError(f"{page}: unsupported schemaFormat {ref['schemaFormat']}")
        path = source(root, ref["path"])
        if path.suffix not in (".json", ".yaml", ".yml") or not path.is_file():
            raise ValueError(f"{page}: missing JSON/YAML schema: {ref['path']}")
        if path.stat().st_size > 4_000_000:
            raise ValueError(f"{page}: schema exceeds browser's 4 MB limit: {path}")
        # Parse for a useful build-time failure; retain original bytes for publication.
        text = read_text(root, path, f"schema path {ref['path']}")
        try:
            value = json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)
        except (ValueError, yaml.YAMLError) as error:
            raise ValueError(f"{page}: invalid schema source {ref['path']}: {error}") from error
        if not isinstance(value, (dict, bool)):
            raise ValueError(f"{page}: schema must be an object or a JSON Schema boolean")
        definition = ref.get("definition")
        if definition is not None:
            if (not isinstance(definition, list) or len(definition) != 2
                    or not all(isinstance(v, str) and v for v in definition)):
                raise ValueError(f"{page}: definition must be [moduleId, elementId]")
            modules = value.get("modules", []) if isinstance(value, dict) else []
            if not isinstance(modules, list):
                raise ValueError(f"{page}: schema source {ref['path']}: modules must be a list")
            for module in modules:
                if isinstance(module, dict) and not isinstance(module.get("elements", []), list):
                    raise ValueError(f"{page}: schema source {ref['path']}: module {module.get('id')!r} elements must be a list")
            if ref["schemaFormat"] != "umf" or not any(
                m.get("id") == definition[0] and any(e.get("id") == definition[1]
                    for e in m.get("elements", []) if isinstance(e, dict))
                for m in modules if isinstance(m, dict)
            ):
                raise ValueError(f"{page}: definition does not exist: {definition}")
        checked.append(ref)
    return checked


def discover(root: Path, config: dict) -> list[dict]:
    sources = {source(root, helix_root(config)), source(root, publish_out(config))}
    entries: dict[str, dict] = {}
    from documentor.site import collect

    pages = {page for folder in sources for page in folder.rglob("*.md")
             if not any(p.startswith(".") for p in page.relative_to(folder).parts)}
    pages.update(path for _, _, published in collect(root, config) for _, path, _ in published)
    pages.update(source(root, page.path) for page in plan(config, root)
                 if page.work == "existing" and source(root, page.path).is_file())
    for page in sorted(pages):
        for ref in references(page, root):
            identity = ref["id"] + "@" + ref["version"]
            path = source(root, ref["path"])
            digest = hashlib.sha256(read_bytes(root, path, "schema")).hexdigest()
            owner = Path(os.path.relpath(page, root)).as_posix()
            entry = {"id": identity, "title": ref["title"], "category": "design",
                     "path": ref["path"], "format": "json" if path.suffix == ".json" else "yaml",
                     "schemaFormat": ref["schemaFormat"], "url": f"sources/{digest}{path.suffix}",
                     "description": f"Version {ref['version']}; source {ref['path']}",
                     "assets": [{"id": "source", "reference": ref["path"],
                                 "url": f"sources/{digest}{path.suffix}", "format": path.suffix[1:],
                                 "dataKind": "schema", "sha256": digest}],
                     "owners": [owner], "version": ref["version"], "sha256": digest}
            if identity in entries:
                previous = entries[identity]
                if any(previous[k] != entry[k] for k in ("path", "sha256", "schemaFormat", "title", "version")):
                    raise ValueError(f"conflicting schema identity {identity}: {owner}")
                if owner not in previous["owners"]:
                    previous["owners"].append(owner)
            else:
                entries[identity] = entry
    if "umf-tablespec" in (config.get("publish") or {}).get("traits", []):
        from documentor.umf_tables import tables

        for path, table in tables(root):
            identity = "tablespec:" + table["table_name"] + "@" + str(table["version"])
            digest = hashlib.sha256(read_bytes(root, source(root, path), "schema")).hexdigest()
            suffix = Path(path).suffix
            entry = {"id": identity, "title": table["table_name"], "category": "tables",
                     "path": path, "format": "yaml", "schemaFormat": "tablespec",
                     "url": f"sources/{digest}{suffix}", "description": f"Source: {path}",
                     "assets": [], "owners": [path], "version": str(table["version"]), "sha256": digest}
            if identity in entries:
                raise ValueError(f"conflicting schema identity {identity}")
            entries[identity] = entry
    if len(entries) > 10_000:
        raise ValueError("schema catalog exceeds browser's 10,000 entry limit")
    return [entries[k] for k in sorted(entries)]


def links(page: Path, root: Path, page_url: str) -> str:
    """Relative links work under both / and deployment prefixes such as /helix/."""
    lines = []
    for ref in references(page, root):
        query = {"schema": ref["id"] + "@" + ref["version"]}
        if ref.get("definition"):
            query["definition"] = json.dumps(ref["definition"], separators=(",", ":"))
        target = posixpath.relpath("schemas/explorer.html", page_url.strip("/"))
        label = html.escape(ref["title"])
        lines.append(f'<li><a href="{target}#{html.escape(urlencode(query), quote=True)}">'
                     f'Explore schema: {label}</a> (version {html.escape(ref["version"])})</li>')
    return '\n<ul class="design-schemas">' + "".join(lines) + "</ul>\n" if lines else ""


def package(root: Path, config: dict) -> Path:
    settings = (config.get("publish") or {}).get("schemas") or {}
    supplied = settings.get("browser_package")
    choices = [local(root, supplied)] if supplied else [
        root / "node_modules/@documentdrivendx/umf-schema-browser",
        root / "website/node_modules/@documentdrivendx/umf-schema-browser"]
    for path in choices:
        if not (path / "package.json").is_file():
            continue
        metadata = json.loads(read_text(root, path / "package.json", "schema browser"))
        if metadata.get("name") != "@documentdrivendx/umf-schema-browser" or metadata.get("version") != BROWSER_VERSION:
            raise ValueError(f"schema browser must be @documentdrivendx/umf-schema-browser@{BROWSER_VERSION}")
        # Verify every released file before copying executable assets.
        manifest = json.loads(read_text(root, path / "release-manifest.json", "schema browser"))
        if manifest.get("version") != 1 or not isinstance(manifest.get("sha256"), dict):
            raise ValueError("unsupported schema browser release manifest")
        declared = set(manifest["sha256"])
        required = {"index.js", "package.json", "assets/index.html", "LICENSE-MIT",
                    "LICENSE-APACHE", "THIRD_PARTY_NOTICES.md", "provenance.json"}
        actual = {p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_file()}
        if not required <= declared or actual != declared | {"release-manifest.json", "SHA256SUMS"}:
            raise ValueError("schema browser integrity mismatch: release inventory")
        for name, digest in manifest["sha256"].items():
            file = local(path, name)
            if not file.is_file() or hashlib.sha256(read_bytes(path, file, "schema browser")).hexdigest() != digest:
                raise ValueError(f"schema browser integrity mismatch: {name}")
        return path
    raise ValueError(f"design schemas need @documentdrivendx/umf-schema-browser@{BROWSER_VERSION}; "
                     "install it with your site's package manager, or set publish.schemas.browser_package")


MOUNT = '''import {mountSchemaBrowser} from './browser/index.js';
const base = new URL('./', import.meta.url);
// The iframe's OS preference cannot see an explicit theme on the host page.
// Use the public mount lifecycle when it changes; retain the current route.
const system = matchMedia('(prefers-color-scheme: dark)');
let host = document.documentElement;
try { if (parent !== window) host = parent.document.documentElement; } catch {}
function hostTheme() {
  if (host !== document.documentElement) {
    if (host.classList.contains('dark') || host.dataset.appearance === 'dark') return 'dark';
    if (host.classList.contains('light') || host.dataset.appearance === 'light') return 'light';
    const scheme = host.ownerDocument.defaultView.getComputedStyle(host).colorScheme;
    if (scheme === 'light' || scheme === 'dark') return scheme;
  }
  const saved = localStorage.getItem('color-theme');
  return saved === 'light' || saved === 'dark' ? saved : system.matches ? 'dark' : 'light';
}
let handle;
let theme;
function failed(error) {
  document.getElementById('status').textContent = 'Schema browser failed: ' + error.message;
}

function mount() {
  const next = hostTheme();
  if (next === theme) return;
  theme = next;
  if (handle) handle.destroy();
  document.documentElement.style.colorScheme = theme;
  const current = mountSchemaBrowser(document.getElementById('schema-view'), {
    assetsUrl: new URL('browser/assets/', base).href,
    catalogUrl: new URL('catalog.json', base).href,
    assetBaseUrl: base.href,
    initialRoute: location.hash.slice(1),
    readOnlyLocalFiles: true, theme, height: '85vh', onError: failed,
    onCatalogError: failed,
    onSelect: () => { document.getElementById('status').textContent = ''; },
    onNavigate: selection => {
      const params = new URLSearchParams(Object.entries(selection).filter(([, value]) => typeof value === 'string'));
      history.replaceState(null, '', '#' + params);
    }
  });
  handle = current;
  current.ready.then(() => {
    if (handle !== current) return;
    const query = new URLSearchParams(location.hash.slice(1));
    if (query.has('schema')) return current.select(Object.fromEntries(query));
  }).catch(error => { if (handle === current) failed(error); });
}
mount();
new MutationObserver(mount).observe(host, {attributes: true, attributeFilter: ['class', 'style', 'data-appearance']});
window.addEventListener('storage', mount);
system.addEventListener('change', mount);
window.addEventListener('hashchange', () => {
  const query = new URLSearchParams(location.hash.slice(1));
  if (query.has('schema')) handle.select(Object.fromEntries(query)).catch(failed);
});
'''


def owned_manifest(destination: Path, root: Path, granted: tuple[Path, ...]) -> dict | None:
    """Recognize our inventory, never assume a directory named schemas is ours."""
    path = destination / "manifest.json"
    if destination.is_symlink() or path.is_symlink():
        raise ValueError(f"refusing symlinked schema output: {destination}")
    contained(root, path, "schema output", granted)
    if not path.exists():
        return None
    try:
        data = json.loads(read_text(root, path, "schema output", granted))
        owned = isinstance(data, dict) and data.get("generator") == OWNER
        # Older versions emitted this exact inventory envelope without an owner.
        legacy = (isinstance(data, dict) and set(data) == {"browserVersion", "schemas", "sha256", "indexSha256"}
                  and data.get("browserVersion") == BROWSER_VERSION
                  and isinstance(data.get("schemas"), list))
        hashes = data.get("sha256") if isinstance(data, dict) else None
        if not (owned or legacy) or not isinstance(hashes, dict) or not {
            "catalog.json", "mount.js", "browser/index.js"
        } <= set(hashes) or not isinstance(data.get("indexSha256"), str):
            raise ValueError("not a documentor schema inventory")
        if "manifest.json" in hashes:
            raise ValueError("recursive schema inventory")
        for name, digest in hashes.items():
            if not isinstance(name, str) or not isinstance(digest, str) or len(digest) != 64:
                raise ValueError("invalid schema inventory")
            output_file(destination, name)
        return data
    except (ValueError, OSError) as error:
        raise ValueError(f"refusing unowned schema output {destination}: {error}") from error


def output_file(destination: Path, name: str) -> Path:
    path = local(destination, name)
    if path != destination.resolve() / name:
        raise ValueError(f"refusing symlinked schema output: {destination / name}")
    return path


def remove_owned(destination: Path, manifest: dict, retained: set[str], root: Path,
                 granted: tuple[Path, ...]) -> None:
    """Retire only unchanged files recorded by our previous publication."""
    obsolete = set(manifest["sha256"]) - retained
    for name in obsolete:
        path = output_file(destination, name)
        if path.exists() and hashlib.sha256(read_bytes(root, path, "schema output", granted)).hexdigest() != manifest["sha256"][name]:
            raise ValueError(f"refusing to delete modified schema output: {path}")
    for name in obsolete:
        path = output_file(destination, name)
        if path.is_file():
            remove_file(root, path, "schema output", granted)
    for directory in sorted(destination.rglob("*"), reverse=True):
        if directory.is_dir() and not directory.is_symlink() and not any(directory.iterdir()):
            contained(root, directory, "schema output", granted).rmdir()


def publish(root: Path, config: dict, content: Path, static: Path, check: bool = False,
            granted: tuple[Path, ...] = ()) -> int:
    """Generate/check a site section and its assets. No references means no dependency."""
    entries = discover(root, config)
    destination = static / "schemas"
    index = content / "schemas/_index.md"
    if entries:
        contained(root, destination, "schema output", granted)
        contained(root, index, "schema index", granted)
    if not entries:
        try:
            previous = owned_manifest(destination, root, granted)
        except ValueError:
            return 0  # No references authorize touching an unrelated schema tree.
    else:
        previous = owned_manifest(destination, root, granted)
    if not entries:
        own_index = index.is_file() and not index.is_symlink() and (
            INDEX_MARKER in read_text(root, index, "schema index", granted) or previous is not None and
            hashlib.sha256(read_bytes(root, index, "schema index", granted)).hexdigest() == previous["indexSha256"])
        if check and (previous or own_index):
            raise ValueError("stale schema publication: no remaining references")
        if previous:
            remove_owned(destination, previous, set(), root, granted)
            remove_file(root, destination / "manifest.json", "schema output", granted)
            if not any(destination.iterdir()):
                contained(root, destination, "schema output", granted).rmdir()
        if own_index:
            remove_file(root, index, "schema index", granted)
        return 0
    browser = package(root, config)
    catalog_entries = [{k: v for k, v in e.items() if k not in ("owners", "version", "sha256")} for e in entries]
    catalog = json.dumps({"version": 1, "entries": catalog_entries}, indent=2, ensure_ascii=False) + "\n"
    if len(catalog.encode()) > 8_000_000:
        raise ValueError("schema catalog exceeds browser's 8 MB limit")
    files: dict[str, bytes] = {"catalog.json": catalog.encode(), "mount.js": MOUNT.encode()}
    files["explorer.html"] = ('''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Design schemas</title>
<style>body{background:light-dark(#fff,#111);color:light-dark(#111,#eee)}a{color:light-dark(#0645ad,#8ab4f8)}</style>
<body><p><a href="./" target="_top">Schema index and provenance</a></p>
<p id="status" role="status"></p><div id="schema-view"></div>
<noscript>Enable JavaScript to explore schemas. Source downloads are available in the schema index.</noscript>
<script type="module" src="./mount.js"></script></body></html>''').encode()
    files["browser/index.js"] = read_bytes(root, browser / "index.js", "schema browser")
    for path in sorted((browser / "assets").rglob("*")):
        if path.is_file():
            files["browser/assets/" + path.relative_to(browser / "assets").as_posix()] = read_bytes(root, path, "schema browser")
    for name in ("LICENSE-MIT", "LICENSE-APACHE", "THIRD_PARTY_NOTICES.md", "provenance.json"):
        files[name] = read_bytes(root, browser / name, "schema browser")
    lines = ['---', 'title: Design schemas', 'weight: 8', 'generated: true', '---', '', INDEX_MARKER, '',
             'Explore the schemas referenced by the governed designs. The browser inspects sources; '
             'it does not establish instance validity or semantic compatibility.', '',
             '<p><a href="explorer.html">Open the schema browser in a full window</a></p>', '',
             '<iframe src="explorer.html" title="UMF design schema browser" loading="lazy" '
             'style="width:100%;height:900px;border:0"></iframe>', '', '## Sources and provenance', '']
    for e in entries:
        files[e["url"]] = read_bytes(root, source(root, e["path"]), "schema")
        route = urlencode({"schema": e["id"]})
        lines.extend([f'- <a href="explorer.html#{route}">{html.escape(e["title"])}</a> '
                      f'(version {html.escape(e["version"])}); '
                      f'<a href="{e["url"]}">Download source</a>',
                      f'  Source: <code>{html.escape(e["path"])}</code>; SHA-256: <code>{e["sha256"]}</code>.',
                      '  Referenced by: ' + ', '.join(f'<code>{html.escape(o)}</code>' for o in e["owners"])])
    page = ("\n".join(lines) + "\n").encode()
    manifest = {"generator": OWNER, "browserVersion": BROWSER_VERSION, "schemas": entries,
                "sha256": {k: hashlib.sha256(v).hexdigest() for k, v in sorted(files.items())},
                "indexSha256": hashlib.sha256(page).hexdigest()}
    files["manifest.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    if check:
        if not index.is_file() or read_bytes(root, index, "schema index", granted) != page or any(
            not (destination / k).is_file() or read_bytes(root, destination / k, "schema output", granted) != v
            for k, v in files.items()
        ):
            raise ValueError("stale schema publication; rerun documentor schemas")
        return 0
    if destination.exists() and previous is None and any(destination.iterdir()):
        raise ValueError(f"refusing unowned schema output: {destination}")
    if index.is_symlink() or index.exists() and not (
        INDEX_MARKER in read_text(root, index, "schema index", granted) or previous is not None and
        hashlib.sha256(read_bytes(root, index, "schema index", granted)).hexdigest() == previous["indexSha256"] or
        read_bytes(root, index, "schema index", granted) == page.replace((INDEX_MARKER + "\n\n").encode(), b"")
    ):
        raise ValueError(f"refusing unowned schema index: {index}")
    for name in files:
        path = output_file(destination, name)
        if previous and path.exists() and name != "manifest.json" and name not in previous["sha256"]:
            raise ValueError(f"refusing to overwrite unowned schema file: {path}")
    if previous:
        remove_owned(destination, previous, set(files), root, granted)
    for name, data in files.items():
        write_bytes(root, output_file(destination, name), data, "schema output", granted)
    write_bytes(root, index, page, "schema index", granted)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--content", help="content output directory (default: site's Hugo content root)")
    parser.add_argument("--static", help="asset output directory (default: site's static directory)")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    root = find_root(Path(args.root).resolve())
    config = config_of(root)
    from documentor.site import schema_output_dirs
    try:
        content, static = schema_output_dirs(root, config)
        typed = [Path(p) for p in (args.content, args.static) if p]
        granted = tuple(g for p in typed for g in operator_grant(root, p))
        return publish(root, config, Path(os.path.abspath(args.content)) if args.content else content,
                       Path(os.path.abspath(args.static)) if args.static else static, args.check, granted)
    except (ValueError, OSError, yaml.YAMLError) as error:
        print(f"documentor schemas: {error}", file=sys.stderr)
        return 1
