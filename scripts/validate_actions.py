#!/usr/bin/env python3
"""validate_actions — guard the mode-contract surface.

Mode contracts under `workflows/modes/*.md` replaced the legacy split between
`workflows/modes/` and `workflows/actions/`. Every mode contract must:

  1. be well-formed — its first H1 is `# <Name>`.
  2. be routed      — every non-underscore mode file is routed in
                      `skills/helix/SKILL.md` under `## Routing Rules`, and
                      every underscore shared contract (`_authoring.md`,
                      `_report.md`) is referenced in `skills/helix/SKILL.md`.
  3. not reintroduce a parallel `workflows/actions/` directory.

Run by `just test` via tests/validate-actions.sh.

Exit 0 on success; non-zero with a per-offender report otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODES_DIR = REPO_ROOT / "workflows" / "modes"
LEGACY_ACTIONS_DIR = REPO_ROOT / "workflows" / "actions"
SKILL_MD = REPO_ROOT / "skills" / "helix" / "SKILL.md"
H1_CONTRACT = re.compile(r"^#\s+\S")


def first_h1(text: str) -> str | None:
    for line in text.splitlines():
        if line.startswith("# "):
            return line.strip()
    return None


def main() -> int:
    if LEGACY_ACTIONS_DIR.exists():
        print(
            f"FAIL: legacy {LEGACY_ACTIONS_DIR.relative_to(REPO_ROOT)} must not exist; "
            "put mode contracts under workflows/modes/ (one statement of each behavior).",
            file=sys.stderr,
        )
        return 1

    if not MODES_DIR.is_dir():
        print(f"FAIL: modes directory not found: {MODES_DIR}", file=sys.stderr)
        return 2

    skill_text = SKILL_MD.read_text(encoding="utf-8")
    sec = re.search(r"^## Routing Rules\n(.*?)^## ", skill_text, re.S | re.M)
    if not sec:
        print("FAIL: Routing Rules section missing from skills/helix/SKILL.md", file=sys.stderr)
        return 1

    routed: set[str] = set()
    for line in sec.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] not in ("User intent",) and not set(cells[0]) <= set("-: "):
            routed.add(cells[1])

    modes = sorted(MODES_DIR.glob("*.md"))
    if not modes:
        print(f"FAIL: no mode contracts found under {MODES_DIR}", file=sys.stderr)
        return 2

    malformed: list[str] = []
    unregistered: list[str] = []

    for path in modes:
        h1 = first_h1(path.read_text(encoding="utf-8"))
        if h1 is None or not H1_CONTRACT.match(h1):
            malformed.append(f"{path.relative_to(REPO_ROOT)} — first H1 is {h1!r}, expected '# <Name>'")
        if path.name.startswith("_"):
            if f"modes/{path.name}" not in skill_text:
                unregistered.append(
                    f"{path.relative_to(REPO_ROOT)} — shared contract not referenced in skills/helix/SKILL.md"
                )
        elif path.stem not in routed:
            unregistered.append(
                f"{path.relative_to(REPO_ROOT)} — mode '{path.stem}' not routed in skills/helix/SKILL.md"
            )

    if malformed:
        print("Malformed mode contracts (missing H1):", file=sys.stderr)
        for m in malformed:
            print(f"  - {m}", file=sys.stderr)
    if unregistered:
        print("Unregistered mode contracts (not wired into any route):", file=sys.stderr)
        for u in unregistered:
            print(f"  - {u}", file=sys.stderr)

    if malformed or unregistered:
        return 1

    print(f"OK: {len(modes)} mode contracts well-formed and registered.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
