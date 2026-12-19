"""prose_audit — measure an instance's prose against its voice profile.

Used by validate-instance.py. Reads the rules from `workflows/voice.yml`: each profile's `limits`
(words per sentence, sentences per paragraph or list item, words per table cell) and the shared
`prose` phrase lists. A type's `meta.yml` may add `prose.budget_words`, a word budget for the whole
instance. The procedure that resolves the findings is `workflows/references/writing-pass.md`.

What is read: paragraphs, list items, table cells, and block quotes. What is not: frontmatter,
headings, fenced code, HTML comments, and generated blocks between
`<!-- <name>: ... -->` and `<!-- /<name> -->` markers. A collapsed `<details>` block is read but
does not count toward the budget. A type's `meta.yml` may list `prose.skip_lines`, regular
expressions for lines that hold machine-read fields (a slide's `**Visual**:` spec), which are not
prose and are not read. Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
TABLE_RULE = re.compile(r"^\|[\s:|-]+\|?$")
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
TAG = re.compile(r"<[^>]+>")
EMPHASIS = re.compile(r"(?<!\w)([*_])(\S(?:.*?\S)?)\1(?!\w)")
MENTION = re.compile(r'"[^"]*"|“[^”]*”|`[^`]*`')
GENERATED_OPEN = re.compile(r"^<!-- ([\w-]+): [^>]*-->$")
FENCE = re.compile(r"^(`{3,}|~{3,})")
ABBREVIATIONS = ("e.g.", "i.e.", "etc.", "vs.")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Za-z0-9`\"(\[*_])")
SNIPPET_WORDS = 8


@dataclass(frozen=True)
class Unit:
    line: int
    text: str
    kind: str  # paragraph or cell
    counted: bool  # counts toward a word budget
    item: str = ""  # a list item's raw text, emphasis kept (for the bold-label rule)


@dataclass(frozen=True)
class Limits:
    sentence_words: int
    paragraph_sentences: int
    cell_words: int
    budget_words: int = 0


def plain(text: str) -> str:
    text = TAG.sub(" ", LINK.sub(r"\1", text)).replace("**", "").replace("__", "")
    return " ".join(EMPHASIS.sub(r"\2", text).split())


def sentences(text: str) -> list[str]:
    guarded = text
    for abbreviation in ABBREVIATIONS:
        guarded = guarded.replace(abbreviation, abbreviation.replace(".", "\0"))
    return [s.replace("\0", ".") for s in SENTENCE_END.split(guarded) if s.strip()]


def words(text: str) -> int:
    return len(text.split())


class _Scanner:
    """Walks body lines and yields the prose units, tracking what to skip."""

    def __init__(self, closers: set[str], skip: list[re.Pattern[str]]) -> None:
        self.closers = closers  # generated-block names whose closing marker exists
        self.skip = skip  # lines that hold machine-read fields, not prose
        self.fence = ""  # the open fence's marker (``` or ~~~, at least that long), or ""
        self.comment = False
        self.generated: str | None = None
        self.details = False
        self.units: list[Unit] = []
        self.current: list[str] = []
        self.start = 0
        self.item = False

    def close(self) -> None:
        if self.current:
            raw = " ".join(self.current)
            self.units.append(Unit(self.start, plain(raw), "paragraph", not self.details, raw if self.item else ""))
            self.current = []

    def hidden(self, stripped: str) -> bool:
        """Fenced code and generated blocks, including their marker lines."""
        if self.fence:
            if stripped.startswith(self.fence) and not stripped.lstrip(self.fence[0]):
                self.fence = ""
            return True
        if not self.comment and (opened := FENCE.match(stripped)):
            self.fence = opened[1]
            return True
        if self.generated:
            if stripped.startswith(f"<!-- /{self.generated}"):
                self.generated = None
            return True
        opened = GENERATED_OPEN.match(stripped)
        if opened and opened[1] in self.closers and not self.comment:
            self.generated = opened[1]
            return True
        return False

    def uncomment(self, line: str) -> str:
        """The line without HTML comments, which may open or close mid-line; visible text on either side stays.
        A `<!--` inside an inline code span does not open a comment."""
        out = ""
        while True:
            if self.comment:
                end = line.find("-->")
                if end < 0:
                    return out
                line, self.comment = line[end + 3:], False
            else:  # a `<!--` inside an inline code span is text, not a comment
                start = re.sub(r"`[^`]*`", lambda m: " " * len(m.group()), line).find("<!--")
                if start < 0:
                    return out + line
                out, line, self.comment = out + line[:start], line[start + 4:], True

    def skipped(self, stripped: str) -> bool:
        if any(pattern.search(stripped) for pattern in self.skip):
            return True
        if stripped.startswith("<details"):
            self.details = True
        elif stripped.startswith("</details"):
            self.details = False
        return stripped.startswith(("<details", "</details", "<summary"))

    def take(self, number: int, line: str) -> None:
        if self.hidden(line.strip()):
            self.close()
            return
        line = self.uncomment(line)
        stripped = line.strip()
        if self.skipped(stripped):
            self.close()
            return
        if not stripped or stripped.startswith(("#", ">", "|")):
            self.close()
            if stripped.startswith("|") and not TABLE_RULE.match(stripped):
                cells = [plain(c) for c in stripped.strip("|").split("|")]
                self.units += [Unit(number, c, "cell", not self.details) for c in cells if c]
            elif stripped.startswith(">"):
                self.units.append(Unit(number, plain(stripped.lstrip("> ")), "paragraph", False))
            return
        if LIST_ITEM.match(line) or not self.current:
            self.close()
            self.start = number
            self.item = bool(LIST_ITEM.match(line))
        self.current.append(LIST_ITEM.sub("", stripped))


def units(body: str, base: int, skip_lines: list[str] | None = None) -> list[Unit]:
    """The prose units of a body whose first line is line `base` of the file."""
    skip = [re.compile(pattern) for pattern in skip_lines or []]
    scanner = _Scanner(set(re.findall(r"<!-- /([\w-]+)", body)), skip)
    for offset, line in enumerate(body.splitlines()):
        scanner.take(base + offset, line)
    scanner.close()
    return scanner.units


def snippet(text: str) -> str:
    head = text.split()[:SNIPPET_WORDS]
    return " ".join(head) + (" ..." if words(text) > SNIPPET_WORDS else "")


def phrases(voice: dict) -> dict[str, str]:
    """Every phrase a profile avoids, mapped to what to write instead."""
    prose = voice.get("prose") or {}
    found: dict[str, str] = {}
    for group in ("avoid_phrases", "information_only", "pronouns"):
        found.update({str(k): str(v) for k, v in (prose.get(group) or {}).items()})
    return found


def limits_for(voice: dict, profile: str, budget_words: int = 0) -> Limits | None:
    entry = ((voice.get("profiles") or {}).get(profile) or {}).get("limits")
    if not entry:
        return None
    return Limits(
        int(entry["sentence_words"]),
        int(entry["paragraph_sentences"]),
        int(entry["cell_words"]),
        int(budget_words or 0),
    )


def audit(
    body: str, base: int, limits: Limits, avoid: dict[str, str], skip_lines: list[str] | None = None,
    parsed: list[Unit] | None = None,
) -> list[tuple[str, str, int]]:
    """Each breach as (check, message, line). `parsed` reuses units already read from the body; when it
    is given, `body` and `skip_lines` are not read again, so pass units from this same body."""
    found: list[tuple[str, str, int]] = []
    counted = 0
    for unit in parsed if parsed is not None else units(body, base, skip_lines):
        counted += words(unit.text) if unit.counted else 0
        if unit.kind == "cell" and words(unit.text) > limits.cell_words:
            found.append(("prose.cell", f"{words(unit.text)} words, limit {limits.cell_words}: {snippet(unit.text)}", unit.line))
        if unit.kind == "paragraph":
            parts = sentences(unit.text)
            found += [
                ("prose.sentence", f"{words(s)} words, limit {limits.sentence_words}: {snippet(s)}", unit.line)
                for s in parts
                if words(s) > limits.sentence_words
            ]
            if len(parts) > limits.paragraph_sentences:
                found.append(("prose.paragraph", f"{len(parts)} sentences, limit {limits.paragraph_sentences}: {snippet(unit.text)}", unit.line))
        used = MENTION.sub(" ", unit.text)
        found += [
            ("prose.avoid", f'"{phrase}": {instead}', unit.line)
            for phrase, instead in avoid.items()
            if re.search(rf"(?<![\w-]){re.escape(phrase)}(?![\w-])", used, re.IGNORECASE)
        ]
    if limits.budget_words and counted > limits.budget_words:
        found.insert(0, ("prose.budget", f"{counted} words, budget {limits.budget_words}", base))
    return found
