"""Assemble the guide's pages into a site: the repository's own site when it has one, else a new one.

Usage:
    documentor site [--root DIR] [--site DIR] [--target mkdocs|hugo|static|hextra] [--no-build] [--base-url URL]

Reads the project's `.helix.yml` `publish:` block and the pages under `publish.out` (one directory
per audience), then:

  mkdocs   the repository has a `mkdocs.yml`: the pages are copied under its docs directory
           (`site.content_dir`, default `guide`), with a `nav.yml` fragment to include, and
           nothing else of the site is touched
  hugo     the repository has a Hugo site (`hugo.yaml` or `hugo.toml`, at the root or under
           `website/`): the pages become a section of its content with Hugo front matter
  static   the repository has no site (the default then): a site in documentor's self-contained
           layout is written to `--site` (default `<root>/.helix/site`): a home page with a card
           per audience listing each page and its task, a sidebar per section, each page's kind
           and task above its title, and its sources. Building needs only hugo; no theme module,
           Go, or network (Mermaid diagrams load in the reader's browser)
  hextra   chosen with `site.target: hextra`: the same content as a Hextra project, the theme a
           Hugo module (building needs hugo and go, and the network once)

`site.target` in `.helix.yml` chooses; without it the repository's files decide, as above. Each
audience becomes a section with its pages in order; links between pages become site links, links
to repository files resolve to `publish.site.repo_url` when it is set, and referenced images and
HTML files are copied in. The Markdown pages under `publish.out` stay the record; what is emitted
into a site is rebuilt from them, never edited.

Exit codes: 0 = done, 1 = a page could not be read or the build failed, 2 = usage error.
"""

from __future__ import annotations

import argparse
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from documentor import theme as project_theme
from documentor.check import parse_page
from documentor.lib import (
    FENCE, catalog, audiences, _within, check_tree, config_of, contained, find_root, git_boundary,
    load_audience, load_traits, make_dirs, operator_grant, publish_out, read_text,
    resolved_delegates, wipe, write_text, copy_file,
)

# A link or image; a link's text may hold an image (`[![alt](img.svg)](img.svg)`), rewritten too.
LINK = re.compile(r"(!?\[(?:[^\[\]]|!\[[^\]]*\]\([^)]*\))*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
HREF = re.compile(r'(href=")([^"]+)(")')
ASSET_SUFFIXES = {".png", ".svg", ".jpg", ".jpeg", ".gif", ".webp", ".html", ".pdf"}
HUGO_CONFIGS = ("hugo.yaml", "hugo.yml", "hugo.toml", "config.toml", "config.yaml")


# --- what the repository has ----------------------------------------------------------------------

def mkdocs_config(root: Path) -> Path | None:
    for candidate in (root / "mkdocs.yml", root / "docs" / "mkdocs.yml"):
        if candidate.is_file():
            return candidate
    return None


def hugo_dir(root: Path) -> Path | None:
    for base in (root, root / "website", root / "site", root / "docs"):
        if any((base / name).is_file() for name in HUGO_CONFIGS):
            return base
    return None


def hugo_site_dir(root: Path, config: dict) -> Path | None:
    """The repository's Hugo site: `publish.site.site_dir` when given, else the first found."""
    given = ((config.get("publish") or {}).get("site") or {}).get("site_dir")
    return (root / given) if given else hugo_dir(root)


def _hugo_config(root: Path, site_dir: Path) -> dict:
    for name in HUGO_CONFIGS:
        path = site_dir / name
        if not path.is_file():
            continue
        text = read_text(root, path, "Hugo configuration")
        if name.endswith(".toml"):
            import tomllib

            return tomllib.loads(text)
        return yaml.safe_load(text) or {}
    return {}


def content_root_for(root: Path, config: dict, target: str | None = None) -> Path:
    """Where the site reads its content: `publish.site.content_root`; else, for a Hugo site, the
    directory its `module.mounts` maps to `content` (a site may keep its pages outside its own
    folder), else its `content/`; for a new site, `.helix/site/content`."""
    settings = (config.get("publish") or {}).get("site") or {}
    if settings.get("content_root"):
        return root / settings["content_root"]
    target = target or settings.get("target") or detect_target(root)
    if target == "hugo":
        site_dir = hugo_site_dir(root, config)
        if site_dir is not None:
            mounts = ((_hugo_config(root, site_dir).get("module") or {}).get("mounts")) or []
            for mount in mounts:
                if isinstance(mount, dict) and mount.get("target") == "content" and mount.get("source"):
                    return (site_dir / mount["source"]).resolve()
            return site_dir / "content"
    return root / ".helix" / "site" / "content"


def detect_target(root: Path) -> str:
    if mkdocs_config(root):
        return "mkdocs"
    if hugo_dir(root):
        return "hugo"
    return "static"


def schema_output_dirs(root: Path, config: dict, target: str | None = None,
                       site: Path | None = None) -> tuple[Path, Path]:
    """Resolve schema content and assets with the same target as site assembly."""
    settings = (config.get("publish") or {}).get("site") or {}
    target = target or settings.get("target") or detect_target(root)
    if target == "hugo":
        output = hugo_site_dir(root, config)
        if output is None:
            raise ValueError("no Hugo site found; set publish.site.site_dir")
        return content_root_for(root, config, target), output / "static"
    if target in ("static", "hextra"):
        output = site or root / ".helix/site"
        return output / "content", output / "static"
    raise ValueError(f"schema publishing does not support target: {target}")


# --- the pages -----------------------------------------------------------------------------------------

def ordered_pages(out: Path, audience_id: str, audience: dict, extra: list) -> list[tuple[str, Path, dict]]:
    """(page id, file, entry) in audience order, then project additions, then any other page."""
    replacing = {entry["id"]: entry for entry in extra or []}
    entries = [replacing.pop(e["id"], e) for e in audience.get("pages") or []] + list(replacing.values())
    seen: set[str] = set()
    pages: list[tuple[str, Path, dict]] = []
    for entry in entries:
        path = out / audience_id / f"{entry['id']}.md"
        if path.is_file() and entry["id"] not in seen:
            pages.append((entry["id"], path, entry))
            seen.add(entry["id"])
    for path in sorted((out / audience_id).glob("*.md")):
        if path.stem not in seen:
            pages.append((path.stem, path, {"id": path.stem}))
    return pages


def collect(root: Path, config: dict) -> list[tuple[str, dict, list[tuple[str, Path, dict]]]]:
    publish = config.get("publish") or {}
    out = root / publish_out(config)
    contained(root, out, "publish.out")
    traits = load_traits(config, root, publish.get("traits") or [])
    sections = []
    for audience_id in audiences(config):
        audience = load_audience(audience_id)
        extra = list((publish.get("pages") or {}).get(audience_id) or [])
        for trait in traits:
            extra += [{k: v for k, v in page.items() if k not in ("audience", "flow")}
                      for page in trait.get("pages") or [] if page.get("audience", page.get("flow")) == audience_id]
        contained(root, out / audience_id, "audience folder")
        pages = ordered_pages(out, audience_id, audience, extra)
        for _, path, _ in pages:
            contained(root, path, "guide page")
        sections.append((audience_id, audience, pages))
    return sections


def delegated_pages(config: dict, root: Path, audience_id: str, audience: dict) -> list[tuple[str, str, str]]:
    """(page id, title, body) for each page a trait or the project delegates to a tool the repository already has."""
    publish = config.get("publish") or {}
    titles = {page["id"]: page.get("title", page["id"]) for page in audience.get("pages") or []}
    delegates = [{**value, "page": key} for key, value in resolved_delegates(config, root).items()]
    found = []
    for delegate in delegates:
        part, _, page_id = delegate["page"].partition("/")
        if part != audience_id:
            continue
        body = f"This reference is published by **{delegate['tool']}**"
        body += f", which covers {delegate['covers']}." if delegate.get("covers") else "."
        if delegate.get("url"):
            body += f" [Open it]({delegate['url']})."
        if delegate.get("build"):
            body += f" Build it from the repository with:\n\n```sh\n{delegate['build']}\n```\n"
        found.append((page_id, titles.get(page_id, page_id.replace("-", " ").capitalize()), body + "\n"))
    return found


def page_title(body: str, fallback: str) -> tuple[str, str]:
    """The page's H1 as its title, and the body without it (the site prints the title)."""
    match = re.search(r"^# (.+)$", body, re.M)
    if not match:
        return fallback, body
    return match.group(1).strip(), body[: match.start()] + body[match.end():]


def relative_to(here: str, url: str) -> str:
    """A site-absolute URL made relative to the directory `here`, so a static file works offline."""
    if not url.startswith("/"):
        return url
    path, hash_, anchor = url.partition("#")
    rel = posixpath.relpath(path, here) + ("/" if path.endswith("/") else "")
    return rel + (hash_ + anchor if hash_ else "")


class Linker:
    """Rewrites a page's relative links for the site. `published` maps a page file to its site URL;
    assets are copied under `static_dir/files` and linked at `/files/...` (prefixed with `prefix`, the
    URL of `static_dir`)."""

    def __init__(self, root: Path, static_dir: Path, published: dict[Path, str], repo_url: str, branch: str,
                 prefix: str = "", granted: tuple[Path, ...] = ()) -> None:
        self.root, self.static_dir, self.published = root, static_dir, published
        self.granted = granted
        self.repo_url, self.branch, self.prefix = repo_url.rstrip("/"), branch, prefix.rstrip("/")

    def target(self, page: Path, raw: str) -> str:
        if re.match(r"^[a-z]+:", raw) or raw.startswith(("/", "#")):
            return raw
        path_part, hash_, anchor = raw.partition("#")
        resolved = (page.parent / path_part).resolve()
        suffix = f"#{anchor}" if hash_ else ""
        if resolved in self.published:
            return self.published[resolved] + suffix
        asset = resolved.suffix.lower() in ASSET_SUFFIXES and resolved.is_file()
        if not asset and not (self.repo_url and resolved.exists()):
            return raw
        contained(self.root, resolved, "linked file")
        # A file the project shares from elsewhere in its repository is named from the repository.
        shared = not resolved.is_relative_to(self.root)
        relative = resolved.relative_to(git_boundary(self.root) if shared else self.root)
        if asset:
            relative = Path("_repository") / relative if shared else relative
            destination = self.static_dir / "files" / relative
            url = f"{self.prefix}/files/{relative.as_posix()}"
            if resolved.suffix.lower() == ".html":
                html = read_text(self.root, resolved, "linked file")
                here = f"{self.prefix}/files/{relative.parent.as_posix()}/"
                html = HREF.sub(lambda m: m.group(1) + relative_to(here, self.target(resolved, m.group(2))) + m.group(3), html)
                write_text(self.root, destination, html, "linked file destination", self.granted)
            else:
                copy_file(self.root, resolved, destination, "linked file", self.granted)
            return url + suffix
        kind = "tree" if resolved.is_dir() else "blob"
        return f"{self.repo_url}/{kind}/{self.branch}/{relative.as_posix()}{suffix}"

    def rewrite(self, page: Path, body: str) -> str:
        fences: list[str] = []

        def hold(match: re.Match) -> str:
            fences.append(match.group(0))
            return f"\0FENCE{len(fences) - 1}\0"

        held = FENCE.sub(hold, body)
        def link(match: re.Match) -> str:
            text = LINK.sub(link, match.group(1)[:-2]) + "]("
            return text + self.target(page, match.group(2)) + match.group(3)

        held = LINK.sub(link, held)
        return re.sub(r"\0FENCE(\d+)\0", lambda m: fences[int(m.group(1))], held)


def show_visuals(root: Path, config: dict, body: str) -> str:
    """A page's ```visual id=…``` blocks drawn inline, when the project draws its visuals."""
    from documentor import visuals

    return visuals.embed(body, visuals.directory(root, config), root) if visuals.enabled(config) else body


def front_matter(data: dict) -> str:
    return "---\n" + yaml.safe_dump(data, sort_keys=False, allow_unicode=True) + "---\n\n"


def sources_block(sources: list[str]) -> str:
    if not sources:
        return ""
    items = "".join(f"<li><code>{s}</code></li>" for s in sources)
    return f'\n\n<details class="guide-sources"><summary>Built from {len(sources)} sources</summary><ul>{items}</ul></details>\n'


# --- Hugo (an existing site, or a new Hextra one) --------------------------------------------------

def emit_hugo(root: Path, config: dict, site_dir: Path, content_dir: str, hextra: bool,
              inline_sources: bool = True, content_base: Path | None = None,
              granted: tuple[Path, ...] = ()) -> list[dict]:
    """Write the sections and pages under `<site_dir>/content/<content_dir>`; return the sections."""
    publish = config.get("publish") or {}
    settings = publish.get("site") or {}
    sections = collect(root, config)
    prefix = f"/{content_dir}" if content_dir else ""
    base = content_base or site_dir / "content"
    content = base / content_dir if content_dir else base
    out = root / publish_out(config)
    if out.resolve().is_relative_to(content.resolve()):
        print(f"documentor site: {content} holds the guide's own pages ({out}); set site.content_dir elsewhere", file=sys.stderr)
        raise SystemExit(2)
    wipe(root, content, "site content directory", granted)
    make_dirs(root, content, "site content directory", granted)
    published = {path.resolve(): (f"{prefix}/{aid}/" if pid == "index" else f"{prefix}/{aid}/{pid}/")
                 for aid, _, pages in sections for pid, path, _ in pages}
    # An existing site's assets go beside its pages, as the record's media do, so the site's own
    # static tree stays untouched; a scaffolded site keeps them under its static directory.
    linker = Linker(root, content if content_base else site_dir / "static", published, settings.get("repo_url", ""), settings.get("branch", "main"), prefix, granted)
    docs = {"type": "docs", "sidebar": {"open": True}} if hextra else {}
    home_sections = []
    for weight, (aid, audience, pages) in enumerate(sections, start=1):
        section_dir = content / aid
        make_dirs(root, section_dir, "site section", granted)
        position = {entry["id"]: i for i, entry in enumerate(audience.get("pages") or [], start=1)}
        listed = []
        for order, (pid, path, entry) in enumerate(pages, start=1):
            page = parse_page(path, root)
            if page is None:
                print(f"documentor site: {path} has no helix:publish header", file=sys.stderr)
                raise SystemExit(1)
            title, body = page_title(page.body, entry.get("title", pid))
            sources = [spec for spec, _ in page.sources]
            meta = {"title": title, "weight": position.get(pid, 100 + order), "sources": sources,
                    "task": entry.get("task", ""),
                    # `kind` is reserved front matter in Hugo (removed in v0.144), so the page kind is `page_kind`.
                    "page_kind": page.meta.get("kind", entry.get("kind", ""))} | docs
            lead = ""
            if meta["page_kind"] and hextra:
                lead += f'<p class="guide-kind">{meta["page_kind"]}</p>\n\n'
            if meta["task"] and hextra:
                lead += f'<p class="guide-task">{meta["task"]}</p>\n\n'
            from documentor.schemas import links as schema_links

            text = front_matter(meta) + lead + linker.rewrite(path, show_visuals(root, config, body)) + schema_links(path, root, published[path.resolve()]) + (sources_block(sources) if inline_sources else "")
            write_text(root, section_dir / ("_index.md" if pid == "index" else f"{pid}.md"), text, "site page", granted)
            listed.append({"title": title, "url": published[path.resolve()], "task": entry.get("task", "")})
        for pid, title, text in delegated_pages(config, root, aid, audience):
            meta = {"title": title, "weight": position.get(pid, 100 + len(listed)), "page_kind": "reference"} | docs
            write_text(root, section_dir / f"{pid}.md", front_matter(meta) + text, "site page", granted)
            listed.append({"title": title, "url": f"{prefix}/{aid}/{pid}/", "task": ""})
        if not (section_dir / "_index.md").exists():
            meta = {"title": audience.get("title", aid), "weight": weight} | docs
            write_text(root, section_dir / "_index.md", front_matter(meta) + (audience.get("reader", "") + "\n"), "site page", granted)
        home_sections.append({"id": aid, "title": audience.get("title", aid), "reader": audience.get("reader", ""),
                              "url": f"{prefix}/{aid}/", "pages": listed, "weight": weight})
    if content_dir:
        meta = {"title": settings.get("title", "Guide"), "weight": settings.get("weight", 10)} | docs
        write_text(root, content / "_index.md", front_matter(meta) + (settings.get("description", "") + "\n"), "site page", granted)
    return home_sections


def hue(color: str) -> tuple[int, int]:
    """A hex color's hue and saturation, which Hextra takes as its primary color."""
    import colorsys

    r, g, b = (int(color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    return round(h * 360), round(s * 100)


def presentations(root: Path, config: dict, site: Path, weight: int, hextra: bool,
                  granted: tuple[Path, ...] = ()) -> list[dict]:
    """The model's presentations as a site section: each view marked `present = true`, rendered by
    `documentor tour --render` under the site's static files, and each field guide page beside them.
    A view that cannot be rendered on this host (no Node, Eraser, or Chromium) is left out, and said."""
    from documentor.architecture import model as am
    from documentor.architecture import tour

    path = am.default_model(root)
    if not path.is_file():
        return []
    contained(root, path, "architecture model")
    model = am.load(path, root)
    out = site / "static" / "presentations"
    listed = []
    for view in model.views.values():
        if view.present:
            args = ["--root", str(root), "--view", view.id, "--out", str(out / view.id), "--render"]
            args += ["--journey", view.journey] if view.journey else []
            try:
                status = tour.main(args, granted=granted)
            except SystemExit as stop:
                status = stop.code or 1
            if status == 0 and (out / view.id / "present.html").is_file():
                journey = model.journeys.get(view.journey)
                listed.append({"title": view.title or (journey.title if journey else view.id),
                               "url": f"/presentations/{view.id}/present.html",
                               "task": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", journey.takeaway if journey else view.takeaway)})
            else:
                print(f"documentor site: presentation {view.id} not rendered (see `documentor doctor`)", file=sys.stderr)
        elif view.type == "field-guide":
            from documentor.cli import views_dir

            page = views_dir(root, config, path) / view.document
            if page.is_file():
                copy_file(root, page, out / f"{view.id}.html", "field guide", granted)
                listed.append({"title": view.title or "Field guide", "url": f"/presentations/{view.id}.html",
                               "task": view.takeaway})
    if not listed:
        return []
    meta = {"title": "Presentations", "weight": weight} | ({"type": "docs"} if hextra else {})
    body = "".join(f"- [{p['title']}]({p['url']})" + (f": {p['task']}" if p.get("task") else "") + "\n" for p in listed)
    section = site / "content" / "presentations"
    write_text(root, section / "_index.md", front_matter(meta) + "Each one plays on one screen; the arrow keys step through it.\n\n" + body,
               "site page", granted)
    return [{"id": "presentations", "title": "Presentations", "reader": "Anyone walking through the system in a room.",
             "url": "/presentations/", "pages": listed, "weight": weight}]


def scaffold_hextra(root: Path, config: dict, site: Path, run_hugo: bool, base_url: str | None) -> int:
    """A new Hextra site from the pages: a home page with a card per audience, one section each."""
    settings = (config.get("publish") or {}).get("site") or {}
    granted = operator_grant(root, site)
    wipe(root, site, "site directory", granted)
    make_dirs(root, site, "site directory", granted)
    sections = emit_hugo(root, config, site, "", hextra=True, granted=granted)
    sections += presentations(root, config, site, len(sections) + 1, hextra=True, granted=granted)
    title = settings.get("title", root.name)
    cards = "".join(f'  {{{{< card link="{s["url"].strip("/")}/" title="{s["title"]}" subtitle="{s["reader"]}" >}}}}\n'
                    for s in sections)
    home = (f"---\ntitle: {title}\nlayout: hextra-home\n---\n\n"
            f'<div class="hx:mt-6 hx:mb-6">\n{{{{< hextra/hero-headline >}}}}\n  {title}\n{{{{< /hextra/hero-headline >}}}}\n</div>\n\n'
            f'<div class="hx:mb-12">\n{{{{< hextra/hero-subtitle >}}}}\n  {settings.get("description", "")}\n'
            f"{{{{< /hextra/hero-subtitle >}}}}\n</div>\n\n{{{{< cards >}}}}\n{cards}{{{{< /cards >}}}}\n")
    for s_ in sections:
        lines = [f"- [{p['title']}]({p['url'].lstrip('/')})" + (f": {p['task']}" if p.get("task") else "") for p in s_["pages"]]
        if lines:
            home += f"\n## {s_['title']}\n\n{s_['reader']}\n\n" + "\n".join(lines) + "\n"
    write_text(root, site / "content" / "_index.md", home, "site page", granted)
    accent = settings.get("accent", "#2f6f8f")
    if project_theme.declared(config):
        accent = project_theme.load(root, config).roles.get("accent", accent)
    h, s = hue(accent)
    write_text(root, site / "assets" / "css" / "custom.css",
        f":root{{--primary-hue:{h}deg;--primary-saturation:{s}%;}}\n"
        ".guide-kind{text-transform:uppercase;letter-spacing:.06em;font-size:.75rem;font-weight:600;"
        "color:hsl(var(--primary-hue) var(--primary-saturation) 45%);margin:0}\n"
        ".guide-task{font-size:1.1rem;opacity:.75;margin-top:.25rem}\n"
        ".guide-sources{margin-top:2rem;font-size:.85rem;opacity:.8}\n", "site style", granted)
    menu = [{"name": s["title"], "pageRef": s["url"], "weight": i} for i, s in enumerate(sections, start=1)]
    if settings.get("repo_url"):
        menu.append({"name": "Repository", "url": settings["repo_url"], "weight": 99})
    hugo_config = {
        "baseURL": base_url or settings.get("base_url", "/"),
        "title": title,
        "module": {"imports": [{"path": "github.com/imfing/hextra"}]},
        "markup": {"goldmark": {"renderer": {"unsafe": True}}, "highlight": {"noClasses": False}},
        "menu": {"main": menu},
        "params": {"navbar": {"displayTitle": True}, "theme": {"default": "system", "displayToggle": True},
                   "page": {"width": "wide"}, "footer": {"displayPoweredBy": False}},
    }
    write_text(root, site / "hugo.yaml", yaml.safe_dump(hugo_config, sort_keys=False, allow_unicode=True), "site configuration", granted)
    if not (site / "go.mod").exists():
        write_text(root, site / "go.mod", "module guide\n\ngo 1.21\n", "site module file", granted)
    print(f"wrote {site} (Hextra, {len(list((site / 'content').rglob('*.md')))} pages)")
    if not run_hugo:
        return 0
    hugo_bin = shutil.which("hugo")
    if not hugo_bin or not shutil.which("go"):
        print("documentor site: building a Hextra site needs hugo and go; the project is ready to build", file=sys.stderr)
        return 0
    done = subprocess.run([hugo_bin, "--source", str(site), "--destination", str(site / "public"), "--quiet"], check=False)
    if done.returncode:
        return 1
    print(f"built {site / 'public'}")
    return 0


def scaffold_static(root: Path, config: dict, site: Path, run_hugo: bool, base_url: str | None) -> int:
    """A new site in the self-contained layout under `catalog/site/`: no theme module, no Go, no
    network at build time (Mermaid loads in the reader's browser). A home page with a card per
    audience listing each page and its task, a sidebar per section, the page's kind and task above
    its title, and the sources it was built from."""
    settings = (config.get("publish") or {}).get("site") or {}
    granted = operator_grant(root, site)
    wipe(root, site, "site directory", granted)
    make_dirs(root, site, "site directory", granted)
    shutil.copytree(catalog() / "site", site, dirs_exist_ok=True)  # the packaged layout, into the empty site
    sections = emit_hugo(root, config, site, "", hextra=False, inline_sources=False, granted=granted)
    sections += presentations(root, config, site, len(sections) + 1, hextra=False, granted=granted)
    title = settings.get("title", root.name)
    write_text(root, site / "content" / "_index.md", front_matter({"title": title, "weight": 0}), "site page", granted)
    hugo_config = {
        "baseURL": base_url or settings.get("base_url", "/"),
        "title": title,
        "relativeURLs": True,
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "markup": {"goldmark": {"renderer": {"unsafe": True}}, "highlight": {"noClasses": False}},
        "params": {"accent": settings.get("accent", "#2f6f8f"), "repo_url": settings.get("repo_url", ""),
                   "description": settings.get("description", ""), "sections": sections},
    }
    if project_theme.declared(config):
        chosen = project_theme.load(root, config)
        assets = project_theme.copy_assets(chosen, site / "static" / "ux-builder", root, granted)
        hugo_config["params"]["theme"] = {"name": chosen.name, "appearance": chosen.appearance,
                                          "dark": bool(chosen.dark), "favicon": f"ux-builder/{assets['favicon']}" if assets["favicon"] else "",
                                          "css": [f"ux-builder/{c}" for c in assets["css"]]}
    write_text(root, site / "hugo.yaml", yaml.safe_dump(hugo_config, sort_keys=False, allow_unicode=True), "site configuration", granted)
    print(f"wrote {site} ({sum(len(s['pages']) for s in sections)} pages in {len(sections)} sections)")
    if not run_hugo:
        return 0
    hugo_bin = shutil.which("hugo")
    if not hugo_bin:
        print("documentor site: hugo is not installed; the Hugo project is ready to build", file=sys.stderr)
        return 0
    done = subprocess.run([hugo_bin, "--source", str(site), "--destination", str(site / "public"), "--quiet"], check=False)
    if done.returncode:
        return 1
    print(f"built {site / 'public'}")
    return 0


def into_hugo(root: Path, config: dict, run_hugo: bool) -> int:
    """The pages as a section of the repository's own Hugo site."""
    settings = (config.get("publish") or {}).get("site") or {}
    site_dir = hugo_site_dir(root, config)
    if site_dir is None:
        print("documentor site: no Hugo site found; set publish.site.site_dir", file=sys.stderr)
        return 2
    contained(root, site_dir, "publish.site.site_dir")
    hextra = "hextra" in str(_hugo_config(root, site_dir).get("module") or "")
    base = content_root_for(root, config, "hugo")
    sections = emit_hugo(root, config, site_dir, settings.get("content_dir", "guide"), hextra, content_base=base)
    print(f"wrote {sum(len(s['pages']) for s in sections)} pages into {base / settings.get('content_dir', 'guide')}"
          f" ({'Hextra' if hextra else 'Hugo'} site)")
    if run_hugo and shutil.which("hugo"):
        check_tree(root, site_dir / "public", "Hugo output directory")
        done = subprocess.run([shutil.which("hugo"), "--source", str(site_dir), "--quiet"], check=False)
        return 1 if done.returncode else 0
    return 0


# --- mkdocs ---------------------------------------------------------------------------------------------

def into_mkdocs(root: Path, config: dict, run_build: bool) -> int:
    """The pages under the mkdocs docs directory, with a nav fragment to include."""
    settings = (config.get("publish") or {}).get("site") or {}
    mk = mkdocs_config(root)
    assert mk is not None
    mk_config = yaml.load(read_text(root, mk, "mkdocs.yml"), Loader=yaml.BaseLoader) or {}
    docs_dir = mk.parent / str(mk_config.get("docs_dir") or "docs")
    content_dir = settings.get("content_dir", "guide")
    content = docs_dir / content_dir
    out = root / publish_out(config)
    sections = collect(root, config)
    # mkdocs copies everything under docs_dir, following symlinks: all of it must be publishable.
    if docs_dir.exists():
        check_tree(root, docs_dir, "mkdocs docs_dir", skip_git=False)
    contained(root, docs_dir, "mkdocs docs_dir")
    contained(root, content, "site content directory")
    if content.resolve() == out.resolve() or out.resolve().is_relative_to(content.resolve()):
        # The guide already lives inside the mkdocs tree: nothing to copy, only the nav to write, and
        # it names every page of the plan that exists (generated, written, adopted, delegated).
        from documentor.lib import plan

        nav = []
        for aid in audiences(config):
            audience = load_audience(aid)
            entries = []
            for page in plan(config, root):
                if page.audience != aid:
                    continue
                path = root / page.path
                if page.work == "delegated":
                    if page.url and re.match(r"^[a-z]+:", page.url):
                        entries.append({page.title: page.url})
                    elif page.url:
                        # The url is written relative to where the page would sit; the nav wants it
                        # relative to the docs directory.
                        target = (root / page.path).parent / page.url
                        try:
                            entries.append({page.title: Path(posixpath.normpath(str(target))).resolve().relative_to(docs_dir.resolve()).as_posix()})
                        except ValueError:
                            pass
                    continue
                parsed = parse_page(path, root) if path.is_file() else None
                if parsed is None:
                    continue
                title = page_title(parsed.body, page.title)[0]
                try:
                    entries.append({title: path.resolve().relative_to(docs_dir.resolve()).as_posix()})
                except ValueError:
                    continue  # a page outside the docs directory cannot be in the nav
            nav.append({audience.get("title", aid): entries})
        write_text(root, out / "nav.yml", "# Include under `nav:` in mkdocs.yml (or let mkdocs-literate-nav read it).\n"
                                     + yaml.safe_dump(nav, sort_keys=False, allow_unicode=True), "mkdocs nav")
        print(f"the pages are already under {docs_dir}; wrote {out / 'nav.yml'}")
        return 0
    wipe(root, content, "site content directory")
    make_dirs(root, content, "site content directory")
    published = {path.resolve(): f"{aid}/{'index' if pid == 'index' else pid}.md" for aid, _, pages in sections for pid, path, _ in pages}
    nav = []
    for aid, audience, pages in sections:
        section = content / aid
        make_dirs(root, section, "site section")
        entries = []
        for pid, path, entry in pages:
            page = parse_page(path, root)
            if page is None:
                print(f"documentor site: {path} has no helix:publish header", file=sys.stderr)
                return 1
            name = "index.md" if pid == "index" else f"{pid}.md"
            # Links between pages stay relative (the layout is the same); other links go through the linker.
            local = {p: posixpath.relpath(published[p], aid) for p in published}
            relinker = Linker(root, content, local, settings.get("repo_url", ""), settings.get("branch", "main"))
            text = relinker.rewrite(path, show_visuals(root, config, page.body)).rstrip("\n") + sources_block([s for s, _ in page.sources])
            write_text(root, section / name, text, "site page")
            title, _ = page_title(page.body, entry.get("title", pid))
            entries.append({title: f"{content_dir}/{aid}/{name}"})
        for pid, title, body in delegated_pages(config, root, aid, audience):
            write_text(root, section / f"{pid}.md", f"# {title}\n\n{body}", "site page")
            entries.append({title: f"{content_dir}/{aid}/{pid}.md"})
        nav.append({audience.get("title", aid): entries})
    write_text(root, content / "nav.yml",
        "# Include under `nav:` in mkdocs.yml (or let mkdocs-literate-nav read it).\n"
        + yaml.safe_dump(nav, sort_keys=False, allow_unicode=True), "mkdocs nav")
    print(f"wrote {sum(len(p) for _, _, p in sections)} pages into {content} and {content / 'nav.yml'}")
    if run_build and shutil.which("mkdocs"):
        # mkdocs empties its site_dir before it builds.
        output = mk.parent / str(mk_config.get("site_dir") or "site")
        if _within(root.resolve(), output.resolve()):
            raise ValueError(f"mkdocs site_dir holds the project, refused: {output}")
        check_tree(root, output, "mkdocs site_dir")
        done = subprocess.run(["mkdocs", "build", "--quiet", "-f", str(mk)], check=False)
        return 1 if done.returncode else 0
    return 0


# Content sections whose committed output must match regeneration.
GENERATED_SITE_SECTIONS = (
    "artifact-types",
    "concerns",
    "artifacts",
    "guide",
    "research",
    "reference/workflow-modes",
    "reference/anti-slop-rules",
    "schemas",
)


# Pages inside a generated section that people write; the generators leave them in place.
HAND_AUTHORED_SECTION_PAGES = ("research/_index.md",)


def _compare_generated_sections(committed: Path, fresh: Path, sections: tuple[str, ...]) -> list[str]:
    """Return human-readable drift messages between committed site content and a fresh build."""
    issues: list[str] = []
    for section in sections:
        committed_dir = committed / section
        fresh_dir = fresh / section
        if not fresh_dir.exists():
            if committed_dir.exists() and any(committed_dir.rglob("*")):
                issues.append(f"{section}: missing regenerated output")
            continue
        fresh_files = {path.relative_to(fresh_dir) for path in fresh_dir.rglob("*") if path.is_file()}
        committed_files = (
            {path.relative_to(committed_dir) for path in committed_dir.rglob("*") if path.is_file()}
            if committed_dir.exists()
            else set()
        )
        for relative in sorted(fresh_files - committed_files):
            issues.append(f"{section}/{relative}: would be added (not committed)")
        for relative in sorted(committed_files - fresh_files):
            issues.append(f"{section}/{relative}: stale (no longer generated)")
        for relative in sorted(fresh_files & committed_files):
            if (committed_dir / relative).read_bytes() != (fresh_dir / relative).read_bytes():
                issues.append(f"{section}/{relative}: content differs from sources")
    return issues


def check_site(root: Path, site: Path, run_build: bool, base_url: str | None, target: str | None = None) -> int:
    """Regenerate into a disposable clone and compare with the committed content tree (no working-tree writes)."""
    config = config_of(root)
    committed = content_root_for(root, config, target)
    try:
        relative = committed.relative_to(root)
    except ValueError as error:
        print(f"documentor site: content root is outside the repository: {committed}", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        clone = Path(tmp) / "work"
        link = subprocess.run(["cp", "-al", str(root), str(clone)], check=False, capture_output=True)
        if link.returncode:
            shutil.copytree(root, clone, symlinks=True, ignore_dangling_symlinks=True)
        clone_content = clone / relative
        kept = {name: (clone_content / name).read_bytes() for name in HAND_AUTHORED_SECTION_PAGES
                if (clone_content / name).is_file()}
        for section in GENERATED_SITE_SECTIONS:
            path = clone_content / section
            if path.exists():
                shutil.rmtree(path)
        for name, data in kept.items():
            (clone_content / name).parent.mkdir(parents=True, exist_ok=True)
            (clone_content / name).write_bytes(data)
        status = build(clone, (clone / site.relative_to(root)) if site.is_relative_to(root) else site,
                       run_build, base_url, target)
        if status:
            return status
        issues = _compare_generated_sections(committed, clone_content, GENERATED_SITE_SECTIONS)
        if issues:
            print("documentor site: generated content drift (re-run without --check and commit):", file=sys.stderr)
            for issue in issues:
                print(f"  {issue}", file=sys.stderr)
            return 1
    return 0


# --- entry -----------------------------------------------------------------------------------------------

def build(root: Path, site: Path, run_build: bool, base_url: str | None, target: str | None = None) -> int:
    try:
        return _build(root, site, run_build, base_url, target)
    except (ValueError, OSError, yaml.YAMLError) as error:
        print(f"documentor site: {error}", file=sys.stderr)
        return 1


def _build(root: Path, site: Path, run_build: bool, base_url: str | None, target: str | None = None) -> int:
    config = config_of(root)
    publish = config.get("publish") or {}
    if not publish:
        print("documentor site: .helix.yml has no publish: block", file=sys.stderr)
        return 2
    settings = publish.get("site") or {}
    target = target or settings.get("target") or detect_target(root)
    collect(root, config)  # refuses pages from outside the repository before anything is written
    granted = ()
    if target in ("static", "hextra"):
        granted = operator_grant(root, site)
        contained(root, site, "site directory", granted)
    # The sections the guide does not write: the record and the project's own generated sections
    # go in first, so a Hugo build sees them; a new site is rebuilt by its scaffold, so they follow it.
    if target in ("hugo",):
        content_root = content_root_for(root, config, target)
        contained(root, content_root, "site content root")
        extra = add_sections(root, config, content_root)
        if extra:
            return extra
    if target == "mkdocs":
        return into_mkdocs(root, config, run_build)
    if target == "hugo":
        from documentor import schemas

        site_dir = hugo_site_dir(root, config)
        if site_dir is None:
            return into_hugo(root, config, run_build)
        try:
            schemas.publish(root, config, *schema_output_dirs(root, config, target, site))
        except (ValueError, OSError, yaml.YAMLError) as error:
            print(f"documentor schemas: {error}", file=sys.stderr)
            return 1
        from documentor import concourse

        try:
            concourse.install(root, config, site_dir)
        except (ValueError, OSError) as error:
            print(f"documentor concourse: {error}", file=sys.stderr)
            return 1
        return into_hugo(root, config, run_build)
    status = (scaffold_hextra if target == "hextra" else scaffold_static)(root, config, site, False, base_url)
    if status:
        return status
    contained(root, site / "content", "site content root", granted)
    extra = add_sections(root, config, site / "content", granted)
    if extra:
        return extra
    from documentor import schemas

    try:
        schemas.publish(root, config, *schema_output_dirs(root, config, target, site), granted=granted)
    except (ValueError, OSError, yaml.YAMLError) as error:
        print(f"documentor schemas: {error}", file=sys.stderr)
        return 1
    from documentor import concourse

    try:
        concourse.install(root, config, site, granted)
    except (ValueError, OSError) as error:
        print(f"documentor concourse: {error}", file=sys.stderr)
        return 1
    link_sections(config, site, root, granted)
    if run_build and shutil.which("hugo"):
        done = subprocess.run([shutil.which("hugo"), "--source", str(site), "--destination", str(site / "public"),
                               "--quiet"], check=False)
        if done.returncode:
            return 1
        print(f"built {site / 'public'}")
    elif run_build:
        print("documentor site: hugo is not installed; the Hugo project is ready to build", file=sys.stderr)
    return 0


def link_sections(config: dict, site: Path, root: Path | None = None, granted: tuple[Path, ...] = ()) -> None:
    """Put the record and the project's generated sections in a scaffolded site's navigation (the
    scaffold wrote it before they existed). Files are checked against `root` (default: `site`)."""
    root = root or site
    settings = (config.get("publish") or {}).get("site") or {}
    added = []
    added.append({"id": "schemas", "title": "Design schemas", "url": "/schemas/",
                  "reader": "Explore the schemas referenced by the designs.", "pages": []})
    if settings.get("record"):
        prefix = settings.get("record_dir", "record")
        added.append({"id": prefix, "title": settings.get("record_title", "Record"), "url": f"/{prefix}/",
                      "reader": "The project's governing documents, as written.", "pages": []})
    for section in settings.get("sections") or []:
        generated = (section or {}).get("generated") or {}
        if generated.get("command"):
            out = str(generated.get("out") or section.get("id"))
            added.append({"id": section.get("id"), "title": section.get("title", section.get("id")),
                          "url": f"/{out}/", "reader": section.get("reader", ""), "pages": []})
    config_file = site / "hugo.yaml"
    if not added or not config_file.is_file():
        return
    hugo = yaml.safe_load(read_text(root, config_file, "site configuration", granted)) or {}
    listed = hugo.setdefault("params", {}).setdefault("sections", [])
    home_path = site / "content" / "_index.md"
    home = read_text(root, home_path, "site page", granted) if home_path.is_file() else ""
    hextra = "layout: hextra-home" in home
    menu = hugo.setdefault("menu", {}).setdefault("main", []) if hextra else []
    for entry in added:
        if not (site / "content" / entry["url"].strip("/")).is_dir():
            continue
        if entry["id"] not in {s.get("id") for s in listed}:
            listed.append(entry | {"weight": len(listed) + 1})
        if hextra:
            if entry["url"].strip("/") not in {
                str(item.get("pageRef", item.get("url", ""))).strip("/") for item in menu
            }:
                menu.append({"name": entry["title"], "pageRef": entry["url"], "weight": len(menu) + 1})
            link = entry["url"].strip("/") + "/"
            if not re.search(r'{{< card\s+[^>]*link="/?' + re.escape(link) + r'"', home):
                # Shortcode arguments must not be broken by a configured quote or newline.
                title = str(entry["title"]).replace('"', '&quot;').replace("\n", " ")
                reader = str(entry["reader"]).replace('"', '&quot;').replace("\n", " ")
                card = f'  {{{{< card link="{link}" title="{title}" subtitle="{reader}" >}}}}\n'
                home = home.replace("{{< /cards >}}", card + "{{< /cards >}}", 1)
    if hextra:
        write_text(root, home_path, home, "site page", granted)
    write_text(root, config_file, yaml.safe_dump(hugo, sort_keys=False, allow_unicode=True), "site configuration", granted)


def add_sections(root: Path, config: dict, content_root: Path, granted: tuple[Path, ...] = ()) -> int:
    """The record (`publish.site.record`) and the project's generated sections (`publish.site.sections`:
    each `{id, title, generated: {command, out}}`, the command run from the root with
    DOCUMENTOR_SECTION_OUT set to its directory under the content root)."""
    import os

    settings = (config.get("publish") or {}).get("site") or {}
    if settings.get("record"):
        from documentor import record

        source, _, project, opts = record.options(root, config)
        # The content root may live outside the checkout (documentor site --site); the build grants
        # exactly that directory to the record's destination check.
        status = record.publish(source, content_root / opts["prefix"], project, opts,
                                allowed_base=content_root)
        if status:
            return status
    for section in settings.get("sections") or []:
        generated = (section or {}).get("generated") or {}
        command = generated.get("command")
        if not command:
            continue
        out = content_root / str(generated.get("out") or section.get("id") or "")
        contained(root, out, f"section {section.get('id')} output", granted)
        env = dict(os.environ, DOCUMENTOR_SECTION_OUT=str(out))
        done = subprocess.run(command, shell=True, cwd=root, env=env, check=False)
        if done.returncode:
            print(f"documentor site: section {section.get('id')} failed: {command}", file=sys.stderr)
            return 1
        print(f"section {section.get('id')}: {command}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="documentor site", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--site", type=Path)
    parser.add_argument("--target", choices=("mkdocs", "hugo", "static", "hextra"))
    parser.add_argument("--no-build", action="store_true")
    parser.add_argument("--check", action="store_true",
                        help="regenerate in a temporary clone and compare with committed content (no working-tree writes)")
    parser.add_argument("--base-url")
    parser.add_argument("--shots", action="store_true", help="after building, screenshot each page (desktop, dark, phone)")
    args = parser.parse_args(argv)
    root = (args.root or find_root(Path.cwd())).resolve()
    # As spelled: a --site typed outside the project is granted, the default or an inside one is not.
    site = Path(os.path.abspath(args.site)) if args.site else root / ".helix" / "site"
    if args.check:
        status = check_site(root, site, not args.no_build, args.base_url, args.target)
    else:
        status = build(root, site, not args.no_build, args.base_url, args.target)
    if status or not args.shots or args.no_build:
        return status
    from documentor import report

    config = config_of(root)
    target = args.target or ((config.get("publish") or {}).get("site") or {}).get("target") or detect_target(root)
    if target == "mkdocs":
        print("documentor site --shots: build the mkdocs site, then screenshot it; mkdocs output is not read here")
        return 0
    public = (hugo_site_dir(root, config) / "public") if target == "hugo" else site / "public"
    out = (root / ".helix" / "shots") if target == "hugo" else site / "shots"
    try:
        return report.shots(public, out, root=root, granted=() if target == "hugo" else operator_grant(root, site))
    except (ValueError, OSError) as error:
        print(f"documentor site --shots: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
