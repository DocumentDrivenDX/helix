"""What would make a guide better.

`gaps` is the list of HELIX artifacts that would improve it (shown by `documentor status`): a written page records each
HELIX artifact it had to be written without (`<!-- helix:gap artifact:<type> -->`), and the list
groups them by artifact, so the artifact that would improve the most pages comes first.

`shots` photographs a built site: each page on a desktop, in dark, and at phone width, with an
index page to look through them.
"""

from __future__ import annotations

import html
import subprocess
from pathlib import Path

from documentor.lib import PagePlan, check_tree, contained, make_dirs, write_text


def gaps(pages: list[PagePlan]) -> list[tuple[str, list[str]]]:
    """(the artifact, the pages written without it), the artifact that would improve most pages first."""
    by_artifact: dict[str, list[str]] = {}
    for page in pages:
        for gap in page.entry.get("gaps") or []:
            by_artifact.setdefault(gap.removeprefix("artifact:"), []).append(page.key)
    return sorted(by_artifact.items(), key=lambda kv: (-len(kv[1]), kv[0]))


def gap_lines(pages: list[PagePlan]) -> list[str]:
    found = gaps(pages)
    if not found:
        return []
    lines = ["", "Artifacts that would improve the guide (ask HELIX for each; the pages listed are then rewritten from it):"]
    lines += [f"  {artifact:24} {len(keys)} page{'s' if len(keys) != 1 else ''}: {', '.join(keys)}" for artifact, keys in found]
    return lines


VIEWS = ("desktop", "dark", "phone")


def shots(public: Path, out: Path, limit: int = 40, root: Path | None = None,
          granted: tuple[Path, ...] = ()) -> int:
    """Screenshots of the built pages (desktop, dark, phone at 390px) under `out`, with
    `out/index.html`, and a report of any page wider than its screen. Rendered by `js/shots.mjs`
    through playwright-core, which installs into the documentor cache with Eraser."""
    import shutil

    from documentor.deliverable import eraser_env

    if not (shutil.which("node") and shutil.which("npm")):
        print("documentor site --shots: needs node and npm")
        return 3
    try:
        env = eraser_env()
    except (RuntimeError, OSError) as error:
        print(f"documentor site --shots: {error}")
        return 3
    pages = sorted(p for p in public.rglob("index.html") if "presentations" not in p.parts)[:limit]
    project = root or public
    for page in pages:
        contained(project, page, "built page", granted)
    make_dirs(project, out, "screenshot folder", granted)
    check_tree(project, out, "screenshot folder", granted)
    script = Path(__file__).parent / "js" / "shots.mjs"
    done = subprocess.run(["node", str(script), str(out), str(public), *map(str, pages)], env=env,
                          capture_output=True, text=True, check=False)
    if done.returncode:
        print(f"documentor site --shots: {done.stderr.strip()[:400]}")
        return 1
    overflow = [line for line in done.stdout.splitlines() if line.startswith("overflow ")]
    rows = []
    for page in pages:
        name = page.parent.relative_to(public).as_posix().replace("/", "-") or "home"
        cells = "".join(f'<figure><a href="{name}.{v}.png"><img src="{name}.{v}.png" loading="lazy" alt="{html.escape(name)}, {v}"></a>'
                        f"<figcaption>{v}</figcaption></figure>" for v in VIEWS)
        rows.append(f"<section><h2>{html.escape(name)}</h2><div class=row>{cells}</div></section>")
    write_text(project, out / "index.html",
        "<!doctype html><meta charset=utf-8><title>Site screenshots</title><style>body{font:15px system-ui;margin:24px}"
        ".row{display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap}figure{margin:0}img{max-height:340px;border:1px solid #ccc}"
        "</style><h1>Site screenshots</h1>" + "".join(f"<p>{html.escape(o)}</p>" for o in overflow) + "".join(rows), "screenshot index", granted)
    print(f"took {len(pages) * len(VIEWS)} screenshots of {len(pages)} pages into {out}")
    for line in overflow:
        print(f"  {line}")
    return 1 if overflow else 0
