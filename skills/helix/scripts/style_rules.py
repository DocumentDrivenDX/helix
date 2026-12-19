"""style_rules — the human-facing style rules, shared by the two scripts that apply them.

check-deliverable.py runs them on a deliverable's titles and slide units; validate-instance.py runs
prose_slop() on the prose of every type with `prose.audience: human`. The phrase lists marked vendored are
copied from sloptimizer; tests/validate-headline-sync.sh keeps them and title_slop() equal to it.
scripts/generate-anti-slop-reference.py publishes them; it and the sync test read the underscored lists by
design. Standard library only.
"""
from __future__ import annotations

import re

# Record identifiers: HELIX-owned, not vendored. A reader outside the project does not have the
# records; name what is cited and keep the id in ddx.links (voice.yml human-facing `avoid`). The prefixes
# cover every catalog id_format.prefix and validate-instance.py's PREFIX_TYPES (tests/validate-deliverable.sh
# checks), plus requirement ids. Two-letter prefixes need the catalog's three digits, so "FR-4" or "US-2" in
# ordinary text is not read as a record. Case-sensitive. Workstream outcome ids (WS-n) are left out: a status
# report traces each outcome row to one by design (voice.yml human-facing `avoid`).
RECORD_PREFIXES = "ADR|API|CONTRACT|DEL|FEAT|NFR|POC|PRD|RISK|SPIKE|STP|UJM"
RECORD_PREFIXES_SHORT = "DB|FR|PP|SD|TA|TD|TP|TS|UF|US"
RECORD_ID = re.compile(rf"\b(?:(?:{RECORD_PREFIXES})-\d+|(?:{RECORD_PREFIXES_SHORT})-\d{{3}})(?:-AC\d+)?\b")

# title.slop: headline shapes that read as generated. A title is one sentence
# with a subject, a verb, and one concrete noun; these are the ways it fails
# that the human-facing voice profile names (reversals, rule-of-three padding,
# flattery, generalizations). Ported from sloptimizer's headline rules so the
# gate holds without that skill installed.
_APOS = r"(?:'|’)"
_LISTICLE_NOUNS = (r"(?:things|reasons|ways|lessons|mistakes|signs|secrets|tips|takeaways|truths|myths|"
                   r"ideas|insights|principles|habits|rules|questions|shifts|changes|factors|points|patterns|steps|keys|pillars|traps)")
_GROUP_NOUNS = (r"(?:teams?|people|leaders|engineers|developers|companies|organi[sz]ations|customers|users|"
                r"buyers|founders|executives|managers|businesses|enterprises|startups)")
_GROUP_VERBS = (r"(?:switch|win|lose|choose|prefer|want|need|trust|buy|adopt|leave|stay|succeed|fail|care|love|"
                r"hate|ignore|struggle|expect|demand|know|forget|resist|deserve)")
_IMPERATIVES = {
    "add", "adopt", "align", "ask", "audit", "build", "buy", "call", "check", "choose", "close", "commit",
    "configure", "count", "cut", "decide", "define", "deploy", "design", "document", "draft", "drive", "edit",
    "find", "fix", "follow", "frame", "get", "give", "go", "grow", "hire", "hold", "install", "join", "keep",
    "launch", "lead", "learn", "let", "list", "make", "map", "measure", "merge", "move", "name", "open", "own",
    "pick", "plan", "publish", "push", "put", "read", "release", "remove", "review", "run", "scale", "see",
    "sell", "send", "set", "share", "ship", "show", "sign", "start", "stop", "take", "tell", "test", "track",
    "train", "try", "turn", "use", "validate", "verify", "watch", "write",
}
_REVERSAL = [re.compile(p, re.I) for p in (
    rf"\b(?:(?:is|are|was|were|do|does|did|has|have|had|will|can|could|should)\s+not|(?:isn|aren|wasn|weren|doesn|don|hasn|haven){_APOS}t)\s*[.!]?$",
    r",\s*not\s+(?:a|an|the|your|our|their|just|only|merely|simply|because)\b",
    r"^not\s+(?:a|an|the|just|only|because)\b",
    r"^(?:less|fewer|more)\b[^,]{1,40},\s*(?:less|fewer|more)\b",
)]
# "X is not Y, but Z": a slide slogan, but also how a document states a negative finding
# ("The vendor does not publish a price, but quotes per contract."), so documents leave these out.
_REVERSAL_BUT = [re.compile(p, re.I) for p in (
    r"\bnot\s+[^,;.]{1,40}?,?\s+but\s+\w",
    rf"\b(?:isn{_APOS}t|aren{_APOS}t|is not|are not|doesn{_APOS}t|don{_APOS}t)\b[^,;.]{{1,60}}[,;.]\s*(?:it{_APOS}s|it is|they{_APOS}re|they are|but)\b",
)]
_FLATTERY = [re.compile(p, re.I) for p in (
    r"\byour best (?:teams?|people|engineers?|work|days?)\b", r"\b(?:teams|people|leaders|companies) like yours?\b",
    r"\bhold(?:s|ing)? (?:ourselves|yourself|yourselves|themselves) to\b", r"\byou deserve\b",
    r"\bthe (?:smartest|best|brightest) (?:teams|people|minds|engineers)\b", r"\byou already (?:know|use|have|do|trust)\b",
    r"\bworld[- ]class\b", r"\bbest[- ]in[- ]class\b", r"\bindustry[- ]leading\b", r"\bthe (?:bar|standard) we (?:set|hold|keep)\b",
)]
_APHORISM = [re.compile(p, re.I) for p in (
    r"\bis the new\b", r"\bthe only \w+ that matters\b", r"\bis everything\b", r"\bmore than ever\b", r"\bdone right\b",
    r"\bis (?:a|the) (?:feature|superpower|multiplier|moat|journey|mindset)\b", r"\bis (?:a|an) (?:nice-to-have|luxury)\b",
    r"\bthe hard way\b", r"\bchanges everything\b",
    r"\bhere to stay\b", r"\bthe future of\b", r"\bwelcome to\b",
    r"^that(?:'|’)?s what makes\b", r"^that is what makes\b",
    r"^(?:this|that) is (?:what|how|why) \w+ (?:works|matters|wins|scales|holds)\b",
    r"\beverything else is (?:detail|plumbing|noise|downstream)\b",
)]
# Slide closers that end a sentence; in document prose they misfire on evidence ("holds latency at scale.").
_APHORISM_CLOSERS = [re.compile(p, re.I) for p in (r"\b(?:wins|matters|counts)\s*[.!]?$", r"\bat scale\s*[.!]?$")]
_COUNT = (
    r"(?:\d[\d,]*|a dozen|dozens|hundreds|thousands|"
    r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?|"
    r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"two|three|four|five|six|seven|eight|nine|ten)"
)
_INVENTORY_VERBS = (
    r"(?:with|has|have|had|offers?|ships?|includes?|provides?|contains?|routes?|spans?|across|covers?|"
    r"supports?|brings?|delivers?|packs?|features?|comes with|made (?:up )?of|consists? of|bundles?|"
    r"holds?|carries|carry|adds?|lists?|boasts?|totals?|comprises?)"
)
_HEDGES = re.compile(
    r"\b(?:also|(?<!not )just|simply|really|actually|basically|essentially|arguably|perhaps|maybe|somewhat|"
    r"quite|very|truly|genuinely|literally|surprisingly|frankly|honestly|fairly|rather|pretty)\b", re.I)
_TITLE_MAX_WORDS, _TITLE_TARGET_WORDS = 10, 8
_MANNERED = (  # vendored from sloptimizer assets/vale/styles/Sloptimizer/ManneredProse.yml; tests/validate-headline-sync.sh keeps it equal
    '\\bearns? (?:its|their) keep\\b',
    '\\b(?:a|the|one) (?:dial|knob|lever) worth (?:turning|pulling)\\b',
    '\\b(?:dials|knobs|levers) (?:to|worth) (?:turn|pull|turning|pulling)\\b',
    '\\bpulls? (?:its|their|his|her) (?:own )?weight\\b',
    '\\bpunch(?:es)? above (?:its|their) weight\\b',
    '\\b(?:do|does|did|doing) (?:the|all the|most of the) heavy lifting\\b',
    '\\b(?:is|are|was|were) doing (?:a lot of|most of the|the real|all the) work\\b',
    '\\bmoves? the needle\\b',
    '\\blow-hanging fruit\\b',
    '\\btable stakes\\b',
    '\\bnorth star\\b',
    '\\bsilver bullet\\b',
    '\\bsecret sauce\\b',
    '\\bunder the hood\\b',
    '\\bdouble-edged sword\\b',
    '\\bcuts both ways\\b',
    '\\ba tale of two\\b',
    "\\bthe lion(?:'|’)s share\\b",
    '\\bboils? down to\\b',
    '\\bthe elephant in the room\\b',
    '\\bthe beating heart of\\b',
    '\\ba breath of fresh air\\b',
    '\\bthrough the lens of\\b',
    '\\bat the intersection of\\b',
    '\\bfirst-class citizen\\b',
    '\\bin lockstep\\b',
    '\\bwears? (?:two|many|several|multiple) hats\\b',
    '\\bpaints? a (?:clear |vivid |fuller |complete )?picture\\b',
    '\\bthe wheels (?:come|came|fall|fell) off\\b',
    '\\bload-bearing (?:assumption|claim|idea|sentence|word|phrase|question|decision|detail|premise|distinction)\\b',
    '\\bthe connective tissue (?:of|between)\\b',
    '\\bthe glue that holds\\b',
    '\\bthe plumbing (?:of|behind|underneath)\\b',
    '\\bthe scaffolding (?:of|for|around)\\b',
    '\\bthe engine (?:of|behind|driving)\\b',
    '\\bshine[sd]? a light on\\b',
    '\\bpeel(?:s|ing)? back the (?:layers|curtain|onion)\\b',
    '\\bthe tip of the iceberg\\b',
    '\\bthe missing piece of the puzzle\\b',
    '\\ba (?:seat|place) at the table\\b',
    '\\bat a crossroads\\b',
    '\\bthe (?:road|path) ahead\\b',
    '\\bfull circle\\b',
)
_STATUS_JARGON = (  # vendored from sloptimizer assets/vale/styles/SloptimizerExternal/StatusJargon.yml (ignorecase); the sync test keeps it equal
    '\\bportability reference\\b',
    '\\brepresentative workload\\b',
    '\\bworking hypothesis\\b',
    '\\bproposed contract\\b',
    '\\bcandidate,? (?:scope open|tbd|pending)\\b',
    '\\bscope (?:open|tbd|to be (?:defined|determined))\\b',
    '\\bfit (?:unproven|tbd|unclear)\\b',
    '\\bnot (?:yet )?committed\\b',
    '\\bdirectionally (?:correct|right|aligned)\\b',
    '\\bunder (?:exploration|consideration|evaluation|investigation)\\b',
    '\\bin flight\\b',
    '\\bto be validated\\b',
    '\\bsubject to (?:validation|confirmation|alignment)\\b',
    '\\bpending (?:alignment|validation|confirmation|decision)\\b',
    '\\baspirational\\b',
    '\\bnascent\\b',
    '\\blighthouse (?:project|use case|customer|initiative)\\b',
    '\\bpathfinder\\b',
    '\\bexemplar\\b',
    '\\bstraw ?man\\b',
    '\\bnaming tbd\\b',
    '\\btbd\\b',
    '\\bwip\\b',
)
_TAXONOMY = (  # vendored from SloptimizerExternal/InternalTaxonomy.yml (case-sensitive, inline (?i:) groups)
    '\\b(?i:zone|plane|pillar|horizon|wave|workstream|swimlane|quadrant|lane|epic|theme)s? \\d{1,2}\\b',
    '\\bP\\d{1,2}(?:[ ,/]+P\\d{1,2})+\\b',
    '\\b(?i:principle|pillar)s? P?\\d{1,2}\\b',
)
_MARKETING = (  # vendored from SloptimizerExternal/MarketingRegister.yml (ignorecase)
    '\\bleverag(?:e|es|ed|ing)\\b',
    '\\bdifferentiat(?:ed|ing|or|ors)\\b',
    '\\bcommoditi[sz](?:e|es|ed|ing|ation)\\b',
    '\\bbest[- ]of[- ]breed\\b',
    '\\benterprise[- ]grade\\b',
    '\\bfuture[- ]proof(?:ed|ing)?\\b',
    '\\bturnkey\\b',
    '\\bholistic(?:ally)?\\b',
    '\\bfrictionless\\b',
    '\\bnext[- ]gen(?:eration)?\\b',
    '\\bsynerg(?:y|ies|istic)\\b',
    '\\bvalue[- ]add(?:ed)?\\b',
    '\\bmission[- ]critical\\b',
    '\\bstate[- ]of[- ]the[- ]art\\b',
    '\\b(?:universal|unified|seamless|delightful) experience\\b',
    '\\bsingle (?:pane|source) of (?:glass|truth)\\b',
    '\\bgoverned (?:conversational|data|ai) access\\b',
)
# HELIX-owned, not vendored from sloptimizer (tests/validate-headline-sync.sh does not touch this
# list): the human-facing voice profile's three named bland-prose smells the mechanical rules above
# cannot see — a title or body can pass every rule above and still read like a policy memo. See
# voice.yml's human-facing `avoid` list, which this ports as a mechanical backstop, not a substitute
# for the editorial "would a person actually say this" pass in the deliverable prompt.
_BUREAUCRATIC_EUPHEMISM = (
    '\\bbefore the (?:decision|review|evaluation|assessment) (?:closes|concludes|finalizes|lands)\\b',
    '\\bthe (?:decision|review|evaluation|assessment) (?:closes|concludes|finalizes|lands)\\b',
    '\\bcloses? the (?:decision|review|evaluation|assessment) on\\b',
    '\\bpending (?:finalization|closure)\\b',
    '\\bconduct(?:s|ed|ing)? an? (?:evaluation|assessment|investigation)\\b',
    '\\bprovide(?:s|d)? (?:clarification|guidance)\\b',
    '\\bactionable insights?\\b',
    '\\brobust (?:framework|solution|process)\\b',
)
# HELIX-owned, not vendored: the negative-parallelism shapes the upstream title rules leave alone because a
# headline may legitimately say "instead of". In a body bullet they are the guidance's own register echoed
# back ("not one it makes", "a guess instead of a record", "never a recommendation"), so they run on shapes
# only. voice.yml's human-facing avoid list names them under negative parallelism and slogan closers.
_BODY_REVERSAL = [re.compile(p, re.I) for p in (
    r"\bnot one (?:it|we|they|this|that) \w+",
    r"\brather than\b",
    r"\b(?:a|an|the) [\w-]+ instead of (?:a|an|the) [\w-]+\s*[.!]?$",
    r",\s*not\s+[a-z][\w-]*(?:\s+[a-z][\w-]*){0,3}\s*(?:[.;]|$)",   # "..., not published for the software" (bare noun or participle)
    r"\bnever (?:a|an|the|to|as)\b",
    r"^(?:skip|ignore|delay|postpone|wait on|do nothing about) [^,]{1,40}, and (?:the|this|that|your|our) \w+",
)]
_EM_DASH = re.compile(r"\u2014|\s\u2013\s|\s--\s")   # an unspaced en dash is a range (2016–2017) and stays
# HELIX-owned: the copula-avoidance and borrowed-authority shapes voice.yml names; bodies and cells only
_COPULA_AVOIDANCE = re.compile(r"\b(?:serves?|stands?|acts?|functions?) as\b|\bboasts?\b", re.I)
_BORROWED_AUTHORITY = re.compile(
    r"\b(?:experts?|analysts?|observers?|many|some|critics?|practitioners?) (?:say|agree|argue|note|believe|consider|suggest)\b"
    r"|\bstudies (?:show|suggest|indicate)\b|\bit is (?:widely|generally|well) (?:known|accepted|regarded|understood)\b"
    r"|\bwidely (?:regarded|considered|seen) as\b", re.I)
_BOLD_LABEL_BULLET = re.compile(r"^\*\*[^*]{1,40}(?:[:.]\*\*|\*\*\s*[:.])")   # **Label**: and **Label:** alike
COUNT_OF = r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten) of (?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b"
TITLE_CASE = r"(?:[A-Z][\w'’-]*|[a-z]{1,3}|[\d$%,.]+|[:;,-]+)(?:\s+(?:[A-Z][\w'’-]*|[a-z]{1,3}|[\d$%,.]+|[:;,-]+))+"
NARRATION = re.compile(
    r"^(?:in )?(?:this|the following|these|the present) (?:brief|page|one-pager|document|memo|deck|slide|profile|paper|section|pages|report|note)\b"
    r"|^here (?:we|you)\b|^the following (?:sections?|pages?|table)\b|^(?:below|above),? (?:we|you)\b|^as (?:shown|described|noted) (?:below|above)\b", re.I)
HEADING_NUMBERS = {"27001", "27701", "9001", "2", "3"}  # standard names (ISO 27001) are labels; the gate keeps SOC 1/2/3 and ISO numbers as text
_CONTAINER_NOUNS = (
    r"(?:capabilit(?:y|ies)|foundations?|layers?|overview|landscape|ecosystem|frameworks?|pillars?|principles|"
    r"considerations|enablers|building blocks|components|dimensions|themes|elements|areas|aspects|fundamentals|"
    r"essentials|basics|highlights|context|background|approach|philosophy|vision|stack|platform|architecture|"
    r"framing|scope|summary|agenda|introduction|recap|takeaways|learnings|observations|reflections|opportunities|"
    r"challenges|implications|next steps|key points|the ask|deep[- ]dive|overview and context)"
)
_SELF_JUSTIFYING = [re.compile(p, re.I) for p in (
    r"^how to read (?:this|the)\b",
    r"^how this (?:slide|page|view|diagram|map) (?:works|is organi[sz]ed|reads)\b",
    r"^what this (?:slide|page|deck|diagram|view|map) (?:shows|means|is saying|tells)\b",
    r"^reading (?:this|the) (?:slide|chart|diagram|map|table)\b",
    r"^(?:a )?note on (?:how to read|reading|method|methodology)\b",
    r"^(?:design |guiding |core |our )?principles? (?:served|applied|honou?red|met|addressed|upheld|in play)\b",
    r"^why (?:we|our|us|the \w+|this|it|that) (?:own|control|built|build|chose|choose|keep|hold|matter|matters|care|need|exist)",
    r"^why (?:this|it|that) (?:matters|is different|is hard|works)\b",
    r"^what (?:stays|remains|does ?n[o'’]t change|we (?:control|own|keep|hold|guarantee))\b",
    r"^(?:the |our |design )?rationale\b",
)]
_TRAILING_COMMENTARY = re.compile(
    r"[.!?]\s+(?:Built|Designed|Intended|Meant|Chosen|Included|Added|Kept|Positioned|Shown|Placed|Retained|Selected)"
    r"\s+(?:as|to|because|for|here|so|since)\b"
    r"|[.!?]\s+(?:Serves|Acts|Exists|Stands|Functions)\s+(?:as|to|because|so)\b"
    r"|[.!?]\s+(?:This|It|That) (?:is|was) (?:the|our|a) (?:worked example|reference|proof point|test case|first step)\b")
_SHAPE_STOPWORDS = frozenset(
    "the a an and or but of to in on for with by from at as is are was were be been being it its this that these those "
    "we our you your they their he she his her not no do does did have has had will can into than then so if when what "
    "which who how all any each every one two three".split())
_TITLE_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "at", "by", "for", "with", "from", "into", "than",
    "that", "this", "these", "those", "it", "its", "is", "are", "was", "were", "be", "been", "as", "if", "when",
    "once", "while", "before", "after", "not", "no", "so", "you", "your", "we", "our", "they", "their", "one",
    "each", "every", "any", "all", "can", "will", "now", "then", "here", "there", "what", "who", "how", "per",
    "own", "back", "up", "out", "under", "over", "more", "less", "most", "much", "very", "just", "only",
}


def _words_n(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9$%][\w$%.,'’-]*", text))


def label_slop(text: str, container: bool = True) -> list[str]:
    """Rules for a unit that stands alone (a slide title, a card label, a caption): container title,
    self-justifying section, shouting label. `container` is off for headings in internal documents."""
    t = text.strip()
    out: list[str] = []
    if container:
        stripped = re.sub(r"[.!?:]+$", "", t)
        if _words_n(stripped) <= 4:
            m = re.fullmatch(rf"(?:[\w&/'’-]+\s+){{0,3}}{_CONTAINER_NOUNS}", stripped, re.I)
            if m:
                out.append(f"container title {m.group(0)!r}; name what the slide shows, not the category it belongs to")
        for p in _SELF_JUSTIFYING:
            m = p.search(t)
            if m:
                out.append(f"self-justifying section {m.group(0)!r}; the text argues for itself, delete it or move the one fact into the subtitle")
                break
    letters = re.sub(r"[^A-Za-z]", "", t)
    if len(letters) >= 6 and letters == letters.upper():
        n = _words_n(t)
        question = re.match(r"^(?:WHAT|WHY|HOW|WHERE|WHEN|WHO)\b", t)
        if (n >= 4 and len(letters) >= 12) or (n >= 2 and question):
            out.append(f"shouting label {t!r}; shorten to a plain noun or delete")
    return out


def external_slop(text: str) -> list[str]:
    """The SloptimizerExternal phrase lists: invented status, internal taxonomy codes, marketing register."""
    out: list[str] = []
    for name, tokens, flags, msg in (
        ("invented status", _STATUS_JARGON, re.I, "use a state the reader already knows: in use, built, specified, idea, not adopted, retired"),
        ("taxonomy code", _TAXONOMY, 0, "the reader does not have the map; name the thing or drop the code"),
        ("marketing register", _MARKETING, re.I, "say the plain noun or verb, or the fact the reader can check"),
    ):
        for pat in tokens:
            m = re.search(pat, text, flags)
            if m:
                out.append(f"{name} {m.group(0)!r}; {msg}")
                break
    return out


def bureaucratic_slop(text: str) -> list[str]:
    """HELIX-owned backstop (not vendored) for the human-facing voice profile's bland-prose smells: a
    bureaucratic noun standing in for a plain verb, an empty precision-adjective on a plain noun. Runs
    on titles and bodies alike, since the offending phrase is as likely in an ask line as a heading."""
    for pat in _BUREAUCRATIC_EUPHEMISM:
        m = re.search(pat, text, re.I)
        if m:
            return [f"bureaucratic euphemism {m.group(0)!r}; say the plain verb and the concrete stakes"]
    return []


def shape_slop(text: str, document: bool = False) -> list[str]:
    """Rules for a non-title unit on a slide (a bullet, a card label, a caption, a verdict): the label rules plus the
    closer shapes a title cannot carry. `document` is set for a sentence of a document's prose: a short table cell
    such as "Architecture" is a value, not a slide label, and the slide closers that misfire on evidence prose
    ("..., not published.", "rather than", "at scale.", trailing commentary) are left out."""
    t = text.strip()
    out = label_slop(t, container=not document)
    reversed_ = False
    for p in _REVERSAL + ([] if document else _REVERSAL_BUT):
        m = p.search(t)
        if m:
            out.append(f"contrastive reversal {m.group(0).strip()!r}; state the positive claim")
            reversed_ = True
            break
    for p in _APHORISM + ([] if document else _APHORISM_CLOSERS):
        m = p.search(t)
        if m:
            out.append(f"pseudo-aphorism {m.group(0)!r}; delete the closer, do not replace it with another")
            break
    for p in _FLATTERY:
        m = p.search(t)
        if m:
            out.append(f"flattery {m.group(0)!r}; replace the compliment with a checkable fact")
            break
    m = None if document else _TRAILING_COMMENTARY.search(t)
    if m:
        out.append(f"trailing commentary {m.group(0)!r}; keep the first sentence, move any status into the label")
    out.extend(bureaucratic_slop(t))
    for p in ([] if reversed_ or document else _BODY_REVERSAL):   # one finding per reversal; the upstream rule wins when both match
        m = p.search(t)
        if m:
            out.append(f"negative parallelism {m.group(0).strip()!r}; state the positive claim and stop")
            break
    if _EM_DASH.search(t):
        out.append("em dash; use a period, a comma, or a colon")
    m = _COPULA_AVOIDANCE.search(t)
    if m:
        out.append(f"copula avoidance {m.group(0)!r}; say is, has, or does")
    m = _BORROWED_AUTHORITY.search(t)
    if m:
        out.append(f"borrowed authority {m.group(0)!r}; name the source or drop the claim")
    if not document:  # a document's units arrive with emphasis stripped; validate-instance checks list items
        out.extend(bold_label(t))
    return out


def bold_label(item: str) -> list[str]:
    """A list item (raw text, emphasis kept) that opens with a bold label, `**Label**:` or `**Label:**`."""
    m = _BOLD_LABEL_BULLET.match(item.strip())
    return [f"bold-label bullet {m.group(0)!r}; write the sentence, or make it a table row"] if m else []


def prose_slop(text: str) -> list[str]:
    """The human-facing avoid list for one sentence or table cell of a document's prose (validate-instance.py runs
    it on every type with `prose.audience: human`): the document shape rules, mannered phrases, narration, the
    external phrase lists, and record identifiers. A cell that is only a dash means "none"."""
    t = text.strip()
    if re.fullmatch(r"[\u2014\u2013-]+", t):
        return []
    out = shape_slop(t, document=True)
    for pat in _MANNERED:
        m = re.search(pat, t, re.I)
        if m:
            out.append(f"mannered phrase {m.group(0)!r}; say what you mean in plain words: the thing, the action, or the number")
            break
    m = NARRATION.search(t)
    if m:
        out.append(f"narration {m.group(0)!r}; give the reader the situation and the finding")
    out.extend(external_slop(t))
    out += [f"record identifier {m.group(0)!r}; name what is cited, and keep the id in ddx.links" for m in RECORD_ID.finditer(t)]
    return out


def _shape_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z'’-]+", text.lower()) if w not in _SHAPE_STOPWORDS and len(w) > 2}


_RESTATEMENT_THRESHOLD = 0.5   # content-word Jaccard at or above this is a restatement
_RESTATEMENT_MIN_WORDS = 4     # units with fewer content words are labels, not candidates


def restatements(shapes: list[str]) -> list[tuple[str, str]]:
    """(text, earlier text) pairs on one slide whose content words overlap by half or more (lexical only)."""
    out: list[tuple[str, str]] = []
    bags = [(t, _shape_words(t)) for t in shapes]
    for i, (t, bag) in enumerate(bags):
        if len(bag) < _RESTATEMENT_MIN_WORDS:
            continue
        for other, obag in bags[:i]:
            if len(obag) < _RESTATEMENT_MIN_WORDS:
                continue
            if len(bag & obag) / len(bag | obag) >= _RESTATEMENT_THRESHOLD:
                out.append((t, other))
                break
    return out


def title_slop(title: str, slide: bool = False, label_heading: bool = False) -> list[str]:
    """Headline slop findings for one title; each is a short message with the match.
    `slide` is a slide title or a heading a reader outside the team will see: the label rules and the external
    phrase lists apply. Off, only the shouting-label check runs, since `## Overview` is a convention inside a team.
    `label_heading` is a reference document's section label (Introduction, Competitive landscape): the container
    rule is off, the external phrase lists stay on."""
    t = title.strip()
    out: list[str] = label_slop(t, container=slide and not label_heading)
    if slide:
        out.extend(external_slop(t))
    out.extend(bureaucratic_slop(t))
    for p in _REVERSAL + _REVERSAL_BUT:
        m = p.search(t)
        if m:
            out.append(f"contrastive reversal {m.group(0).strip()!r}; state the positive claim")
            break
    m = re.search(r"(?<!\d):(?!\d|//)\s*(.+)$", t)
    if m and m.group(1).strip():
        items = [i for i in re.split(r",\s+|\s+(?:and|or)\s+", m.group(1)) if i.strip()]
        if len(items) >= 2:
            out.append(f"colon list {t[m.start():]!r}; keep the one item the unit proves, the list is body")
        else:
            out.append(f"colon reveal {t[m.start():]!r}; write one sentence with a subject and a verb")
    verbs = []
    for seg in re.split(r"[,;]\s+|\.\s+", t):
        seg = re.sub(r"^(?:and|then|or)\s+", "", seg.strip(), flags=re.I)
        w = re.match(r"[A-Za-z]+", seg)
        if w and w.group(0).lower() in _IMPERATIVES:
            verbs.append(w.group(0))
    if len(verbs) >= 3:
        out.append(f"imperative chain {', '.join(verbs)!r}; one verb per title, the steps are body")
    m = re.search(rf"\b(?:two|three|four|five|six|seven|eight|nine|ten|\d+)\s+(?:[\w-]+\s+){{0,2}}?{_LISTICLE_NOUNS}\b", t, re.I)
    if m:
        out.append(f"listicle count {m.group(0)!r}; name the item that matters")
    neg = re.findall(rf"\b(?:no|not|never|nothing|none|nor|without)\b|n{_APOS}t\b", t, re.I)
    if len(neg) >= 2:
        out.append(f"stacked negation {', '.join(neg)!r}; say what it does or keeps")
    item = r"[\w$%'’-]+(?: [\w$%'’-]+){0,3}"
    m = re.search(rf"\b{item},\s+{item},?\s+(?:and|or)\s+[\w$%'’-]+", t, re.I)
    if m:
        out.append(f"rule-of-three list {m.group(0)!r}; keep one concrete noun")
    for p in _FLATTERY:
        m = p.search(t)
        if m:
            out.append(f"flattery {m.group(0)!r}; replace the compliment with a checkable fact")
            break
    for p in _APHORISM + _APHORISM_CLOSERS:
        m = p.search(t)
        if m:
            out.append(f"pseudo-aphorism {m.group(0)!r}; replace the slogan with the claim and its number")
            break
    m = re.search(rf"^{_GROUP_NOUNS}\s+{_GROUP_VERBS}\b", t, re.I) or re.search(rf"\b(?:every|all|any)\s+(?:[\w-]+\s+)?{_GROUP_NOUNS}\b", t, re.I)
    if m:
        out.append(f"universal claim {m.group(0)!r}; scope it to which teams, how many, measured where")
    for pat in _MANNERED:
        m = re.search(pat, t, re.I)
        if m:
            out.append(f"mannered phrase {m.group(0)!r}; say what you mean in plain words: the thing, the action, or the number")
            break
    m = re.search(rf"\b{_INVENTORY_VERBS}\s+(?:(?:over|more than|about|nearly|some|up to|around|another)\s+)?{_COUNT}\s+(?:[\w-]+\s+){{0,2}}?[A-Za-z][\w-]*s\b", t, re.I)
    if m:
        out.append(f"inventory count {m.group(0)!r}; the size of the catalog is body, the title says what it does for the reader")
    m = _HEDGES.search(t)
    if m:
        out.append(f"hedge {m.group(0)!r}; delete it, or scope the claim with a number")
    if _EM_DASH.search(t):
        out.append("em dash; one sentence, no aside")
    n = len(re.findall(r"[A-Za-z0-9$%][\w$%.,'’-]*", t))
    if n > _TITLE_MAX_WORDS:
        out.append(f"over-length ({n} words); aim for {_TITLE_TARGET_WORDS} or fewer, hard stop {_TITLE_MAX_WORDS}")
    return out


def content_words(title: str) -> set[str]:
    """Crude stems of the content words in a title, for the horizontal-logic check."""
    out: set[str] = set()
    for w in re.findall(r"[a-z0-9]+", title.lower()):
        if w in _TITLE_STOPWORDS or len(w) < 3:
            continue
        # light stemming so gates/gate, templates/template, drifting/drift, agreed/agree meet; never below 4 letters
        if w.endswith("ing") and len(w) > 6:
            w = w[:-3]
        elif w.endswith("ed") and len(w) > 5:
            w = w[:-2]
        elif w.endswith("s") and len(w) > 4 and not w.endswith("ss"):
            w = w[:-2] if w.endswith(("ses", "xes", "zes", "ches", "shes")) else w[:-1]
        if w.endswith("e") and len(w) > 4:     # drifted -> drift, agree -> agre: strip a trailing e so both forms match
            w = w[:-1]
        out.add(w)
    return out
