#!/usr/bin/env bash
# Graph profiles (ADR-017): profile files are well-formed and select real
# artifact types, every non-default profile graph is current, and a marker's
# `profile:` keys resolve (absent = software-delivery; unknown = malformed).
set -euo pipefail

. "$(dirname "${BASH_SOURCE[0]}")/../scripts/lib/uvpy.sh"

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }

uvpy - "$repo_root" <<'PYEOF' || fail "profile validation failed"
import sys, subprocess, filecmp, shutil, os, tempfile
from pathlib import Path
import yaml

root = Path(sys.argv[1])
profiles = {p.stem: yaml.safe_load(p.read_text()) for p in sorted((root / "workflows/profiles").glob("*.yml")) if not p.name.endswith(".graph.yml")}
assert "software-delivery" in profiles, "software-delivery profile is required"

types = set()
for meta in (root / "workflows/activities").glob("*/artifacts/*/meta.yml"):
    types.add((yaml.safe_load(meta.read_text()).get("artifact") or {}).get("id") or meta.parent.name)

for pid, prof in profiles.items():
    assert (prof.get("profile") or {}).get("id") == pid, f"{pid}: profile.id must equal file name"
    sel = prof.get("types")
    assert sel == "all" or isinstance(sel, list), f"{pid}: types must be 'all' or a list"
    if sel != "all":
        missing = sorted(set(sel) - types)
        assert not missing, f"{pid}: unknown types {missing}"
        extra = sorted(set(prof.get("locations", {})) - set(sel))
        assert not extra, f"{pid}: locations for unselected types {extra}"
    assert prof["authority"]["cross_graph"] == "advisory", f"{pid}: cross_graph authority must be advisory (ADR-018)"
    assert prof["authority"]["within_graph"] in ("positional", "advisory"), f"{pid}: bad within_graph authority"

# Non-default profile graphs must match what the generator would emit.
for pid in profiles:
    if pid == "software-delivery":
        continue
    committed = root / f"workflows/profiles/{pid}.graph.yml"
    assert committed.is_file(), f"{committed} missing; run scripts/generate_graph.py --profile {pid}"
    backup = tempfile.mktemp()
    shutil.copy(committed, backup)
    subprocess.check_call([sys.executable, str(root / "scripts/generate_graph.py"), "--profile", pid], stdout=subprocess.DEVNULL)
    same = filecmp.cmp(backup, committed, shallow=False)
    shutil.copy(backup, committed)
    assert same, f"DRIFT: {committed.name} is stale; run scripts/generate_graph.py --profile {pid}"

# Marker resolution: absent profile = software-delivery; unknown = malformed.
def resolve(marker):
    errs, ids = [], set()
    for f in marker.get("flows", []):
        if f["id"] in ids: errs.append(f"duplicate id {f['id']}")
        ids.add(f["id"])
        if f.get("profile", "software-delivery") not in profiles:
            errs.append(f"unknown profile {f['profile']}")
    return errs

assert resolve(yaml.safe_load((root / ".helix.yml").read_text())) == [], "repo marker must resolve"
two = {"flows": [{"id": "helix", "root": "docs/helix/"}, {"id": "atlas", "profile": "technology-atlas", "root": "knowledge/"}]}
assert resolve(two) == [], "two-profile marker must resolve"
assert resolve({"flows": [{"id": "x", "profile": "nope", "root": "x/"}]}) == ["unknown profile nope"]
offering = {"flows": [{"id": "offering", "profile": "service-offering", "root": "docs/offering/"}]}
assert resolve(offering) == [], "service-offering marker must resolve"
print("OK: profiles")
PYEOF

# Validation tiers (T4): incomplete content passes at the default tier in an atlas
# flow and fails at the publish tier; software-delivery is strict at both.
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/knowledge" "$tmp/docs/helix"
cat > "$tmp/.helix.yml" <<'YAML'
flows:
  - id: helix
    root: docs/helix/
  - id: atlas
    profile: technology-atlas
    root: knowledge/
YAML
brief() {
  printf -- '---\nddx:\n  id: DB-001\n  type: decision-brief\n  authoring:\n    home: repo\n---\n\n# Incomplete\n\n## Context\n\nOnly context so far.\n'
}
validator="$repo_root/skills/helix/scripts/validate-instance.py"
brief > "$tmp/knowledge/incomplete.md"
brief > "$tmp/docs/helix/incomplete.md"
uvpy "$validator" "$tmp/knowledge/incomplete.md" --catalog "$repo_root/workflows" >/dev/null || fail "incomplete content should pass at the default tier in an atlas flow"
if uvpy "$validator" "$tmp/knowledge/incomplete.md" --catalog "$repo_root/workflows" --tier publish >/dev/null; then fail "incomplete content should fail at the publish tier"; fi
if uvpy "$validator" "$tmp/docs/helix/incomplete.md" --catalog "$repo_root/workflows" >/dev/null; then fail "incomplete content should still fail in software-delivery"; fi

# Scope variants: a reusable component-profile is judged by its own section list.
uvpy "$validator" "$repo_root/workflows/activities/00-discover/artifacts/component-profile/example-reusable.md" --catalog "$repo_root/workflows" >/dev/null \
  || fail "reusable component-profile example should validate"
sed 's/^  scope: reusable/  scope: contextual/' "$repo_root/workflows/activities/00-discover/artifacts/component-profile/example-reusable.md" > "$tmp/as-contextual.md"
if uvpy "$validator" "$tmp/as-contextual.md" --catalog "$repo_root/workflows" >/dev/null; then fail "reusable content labelled contextual should fail"; fi
# A reusable tech-spike (a spike published as knowledge) is judged by its own section list: test
# setup, views affected and reproduction required, no recommendation. Its `answers` link carries
# the number of the open question it answers, and the technology-atlas profile accepts the kind.
spike="$repo_root/tests/fixtures/validate-instance/reusable-spike.md"
mkdir -p "$tmp/knowledge/spikes"
cp "$spike" "$tmp/knowledge/spikes/TS-001-examplestore-restore.md"
for at in "$spike" "$tmp/knowledge/spikes/TS-001-examplestore-restore.md"; do
  uvpy "$validator" "$at" --catalog "$repo_root/workflows" --tier publish >"$tmp/spike.out" 2>&1 || fail "the reusable spike fixture should validate at the publish tier:
$(cat "$tmp/spike.out")"
  grep -q "WARNING\|BLOCKING" "$tmp/spike.out" && fail "the reusable spike fixture should have no findings:
$(cat "$tmp/spike.out")"
done
spike_case() {  # sed expression, expected finding regex
  sed "$1" "$spike" >"$tmp/spike-case.md"
  if uvpy "$validator" "$tmp/spike-case.md" --catalog "$repo_root/workflows" >"$tmp/spike.out" 2>&1; then fail "spike case /$1/ should block"; fi
  grep -Eq "$2" "$tmp/spike.out" || fail "spike case /$1/ should report /$2/:
$(cat "$tmp/spike.out")"
}
spike_case 's/^## Reproduction$/## Reproduction\n\n**RECOMMENDATION**: Adopt it./' "BLOCKING +no_recommendation "
spike_case 's/^## Test Setup$/## Setup/' "BLOCKING +required_sections\.test_setup "
spike_case 's/^## Views Affected$/## Readers/' "BLOCKING +required_sections\.views_affected "
spike_case 's/, question: 2,/,/' "BLOCKING +links\.0\.question "
spike_case 's/question: 2,/question: two,/' "BLOCKING +links\.0\.question "
spike_case '/^  scope: reusable$/d' "BLOCKING +required_sections\.recommendations "
echo "OK: validation tiers and scope variants"

# Pinned publications (T6): a deliverable validated at the publish tier needs pinned sources, and a
# pinned deliverable keeps its sources' content after the living source changes.
pinner="$repo_root/skills/helix/scripts/pin-sources.py"
repo="$tmp/pinrepo"
mkdir -p "$repo/knowledge" "$repo/publications"
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git -C "$repo" init -q
printf -- '---\nddx:\n  id: pg-brief\n  authoring:\n    home: repo\n---\n# PG\n\nversion one\n' > "$repo/knowledge/pg.md"
git -C "$repo" add . && git -C "$repo" commit -q -m v1
cat > "$repo/publications/pub.md" <<'MD'
---
ddx:
  id: DEL-001
  type: deliverable
  authoring:
    home: repo
  links:
    - id: pg-brief
      kind: informed_by
    - id: other-graph-doc
      graph: other-atlas
      kind: informed_by
      rev: sha256:0000000000000000000000000000000000000000000000000000000000000000
---
# Publication
MD
git -C "$repo" add . && git -C "$repo" commit -q -m pub
# pin_findings <doc>: the publish tier's pin_links checks; fails unless the validator printed JSON (exit 0 or 1).
pin_findings() { { uvpy "$validator" "$1" --catalog "$repo_root/workflows" --tier publish --format json || [ $? -eq 1 ]; } \
  | uvpy -c 'import json,sys; print(",".join(sorted(f["check"] for f in json.load(sys.stdin)["findings"] if f["check"].startswith("pin_links"))))'; }
found=$(pin_findings "$repo/publications/pub.md") || fail "validator did not report JSON"
[ "$found" = "pin_links.0" ] || fail "a deliverable with an unpinned link at the publish tier should report pin_links.0, got '$found'"
uvpy "$pinner" pin "$repo/publications/pub.md" >/dev/null || fail "pin should succeed"
grep -q 'rev: git:' "$repo/publications/pub.md" || fail "pin should write a git rev"
found=$(pin_findings "$repo/publications/pub.md") || fail "validator did not report JSON"
[ -z "$found" ] || fail "pinned deliverable should have no pin_links findings, got '$found'"
git -C "$repo" commit -qam pinned
printf 'version two, edited after approval\n' >> "$repo/knowledge/pg.md"
git -C "$repo" commit -qam "assessment evolves"
uvpy "$pinner" check "$repo/publications/pub.md" | grep -q "source has changed since the pin" || fail "check should report source drift"
uvpy "$pinner" materialize "$repo/publications/pub.md" "$tmp/materialized" >/dev/null || fail "materialize should succeed"
grep -q "version one" "$tmp/materialized/knowledge/pg.md" && ! grep -q "version two" "$tmp/materialized/knowledge/pg.md" \
  || fail "materialized source must be the pinned version, not the edited one"
uvpy "$pinner" pin "$repo/publications/pub.md" >/dev/null && git -C "$repo" diff --quiet -- publications/pub.md \
  || fail "re-pinning must not move an existing pin"
echo "OK: pinned publications"

# Unreadable front matter elsewhere is named and skipped; path-form ids (root, relative, non-ASCII)
# and legacy `target:` ids resolve; pin writes each rev under its own link only.
printf -- '---\nddx: true\n---\n# Odd\n' > "$repo/knowledge/odd.md"
printf -- '---\ntitle: [bad\n---\n# Bad\n' > "$repo/knowledge/bad.md"
printf -- '---\ndate: 2026-02-30\n---\n# Bad date\n' > "$repo/knowledge/baddate.md"
printf -- '# No front matter\n' > "$repo/knowledge/plain.md"
printf -- '# Café\n' > "$repo/knowledge/café.md"
cat > "$repo/publications/paths.md" <<'MD'
---
ddx:
  id: DEL-002
  type: deliverable
  authoring:
    home: repo
  links:
    - id: knowledge/plain.md
      kind: informed_by
    - id: ../knowledge/odd.md
      kind: informed_by
    - id: knowledge/café.md
      kind: informed_by
    - id: ../knowledge/café.md
      kind: evaluates
    - target: pg-brief
      kind: informed_by
      graph: elsewhere
      rev: git:0000000
    - target: pg-brief
      kind: evaluates
    - id: pg-brief
      kind: supported_by
---
# Paths
MD
git -C "$repo" add . && git -C "$repo" commit -q -m paths
uvpy "$pinner" pin "$repo/publications/paths.md" >"$tmp/paths.out" 2>&1 || fail "pin with path-form ids should succeed:
$(cat "$tmp/paths.out")"
for f in odd bad baddate; do
  grep -q "skipped   knowledge/$f.md: its ddx.id is not indexed" "$tmp/paths.out" || fail "pin should name knowledge/$f.md as not indexed"
done
grep -q "legacy    pg-brief" "$tmp/paths.out" || fail "pin should say a target: link is read as id:"
uvpy - "$repo/publications/paths.md" <<'PYEOF' || fail "each pinnable link should carry exactly its own rev; the external link must be untouched"
import sys, yaml
text = open(sys.argv[1], encoding="utf-8").read()
links = yaml.safe_load(text.split("---")[1])["ddx"]["links"]
assert text.count("rev: ") == len(links), text  # one rev per link, none written twice
assert "      graph: elsewhere\n      rev: git:0000000\n    - target" in text, text
assert links[5]["rev"] == links[6]["rev"] != links[0]["rev"], links  # pg-brief and the paths commit differ
PYEOF
uvpy "$pinner" check "$repo/publications/paths.md" >"$tmp/paths.out" 2>&1 || fail "check should pass after pin:
$(cat "$tmp/paths.out")"
echo "OK: pin writes each link's own rev"

# Links pin cannot edit safely are refused, and the file stays byte-identical: a value that is an alias,
# a last value that is a block list. A `./` root path resolves; a list kind is skipped.
cat > "$repo/publications/refuse.md" <<'MD'
---
kind: &kind evaluates
ddx:
  id: DEL-004
  links:
    - id: ./knowledge/plain.md
      kind: *kind
    - id: pg-brief
      kind: informed_by
      sections:
        - one
        - two
    - id: pg-brief
      kind: [evaluates]
---
# Refuse
MD
git -C "$repo" add . && git -C "$repo" commit -q -m refuse
cp "$repo/publications/refuse.md" "$tmp/refuse.before"
set +e; uvpy "$pinner" pin "$repo/publications/refuse.md" >"$tmp/refuse.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && cmp -s "$repo/publications/refuse.md" "$tmp/refuse.before" \
  || fail "pin should refuse unsafe edits with exit 1 and leave the file byte-identical (exit $rc):
$(cat "$tmp/refuse.out")"
[ "$(grep -c 'add rev by hand' "$tmp/refuse.out")" = 2 ] && ! grep -q "MISSING   ./knowledge/plain.md: no tracked" "$tmp/refuse.out" \
  || fail "pin should name the alias and block-list links (add rev by hand)
$(cat "$tmp/refuse.out")"
git -C "$repo" rm -q publications/refuse.md && git -C "$repo" commit -q -m "drop refuse"
# A link entry or list that is itself an alias is refused too.
for links in $'  links:\n    - *l\n    - *l' '  links: *s' $'  links:\n    - &m\n      id: knowledge/plain.md\n      kind: evaluates\n    - *m'; do
  printf -- '---\nanchor: &l\n  id: knowledge/plain.md\n  kind: informed_by\nlist: &s\n  - *l\nddx:\n  id: DEL-008\n%s\n---\n# Alias\n' "$links" > "$repo/publications/alias.md"
  cp "$repo/publications/alias.md" "$tmp/alias.before"
  set +e; uvpy "$pinner" pin "$repo/publications/alias.md" >"$tmp/alias.out" 2>&1; rc=$?; set -e
  [ "$rc" = 1 ] && cmp -s "$repo/publications/alias.md" "$tmp/alias.before" && grep -q "add rev by hand" "$tmp/alias.out" \
    || fail "pin should refuse an aliased link entry or list and write nothing (exit $rc):
$(cat "$tmp/alias.out")"
done
rm "$repo/publications/alias.md"
echo "OK: pin refuses links it cannot edit safely"

# A blank `rev:`, also as the first key of a list item, is filled in place, never duplicated.
cat > "$repo/publications/fill.md" <<'MD'
---
ddx:
  id: DEL-006
  links:
    - rev:
      id: knowledge/plain.md
      kind: informed_by
    - id: knowledge/café.md
      kind: evaluates
      rev:
---
# Fill
MD
git -C "$repo" add . && git -C "$repo" commit -q -m fill
uvpy "$pinner" pin "$repo/publications/fill.md" >"$tmp/fill.out" 2>&1 || fail "pin should fill blank and orphaned revs:
$(cat "$tmp/fill.out")"
uvpy - "$repo/publications/fill.md" <<'PYEOF' || fail "each link should carry exactly one filled rev, with the list item intact"
import sys, yaml
text = open(sys.argv[1], encoding="utf-8").read()
links = yaml.safe_load(text.split("---")[1])["ddx"]["links"]
assert text.count("rev:") == 2 and "    - rev: git:" in text, text
assert all(str(l["rev"]).startswith("git:") for l in links), links
PYEOF
git -C "$repo" rm -qf publications/fill.md && git -C "$repo" commit -q -m "drop fill"
# An unpinned link followed by a link whose first key is a blank rev: both are pinned.
printf -- '---\nddx:\n  id: DEL-009\n  links:\n    - id: knowledge/plain.md\n      kind: informed_by\n    - rev:\n      id: knowledge/café.md\n      kind: evaluates\n---\n# Next\n' > "$repo/publications/next.md"
git -C "$repo" add . && git -C "$repo" commit -q -m next
uvpy "$pinner" pin "$repo/publications/next.md" >"$tmp/next.out" 2>&1 || fail "pin should fill a first-key blank rev after an unpinned link:
$(cat "$tmp/next.out")"
uvpy - "$repo/publications/next.md" <<'PYEOF' || fail "both links should carry one git rev"
import sys, yaml
text = open(sys.argv[1], encoding="utf-8").read()
links = yaml.safe_load(text.split("---")[1])["ddx"]["links"]
assert text.count("rev:") == 2 and all(str(l["rev"]).startswith("git:") for l in links), text
PYEOF
git -C "$repo" rm -qf publications/next.md && git -C "$repo" commit -q -m "drop next"
echo "OK: pin fills blank and orphaned revs in place"

# A cited source whose front matter breaks after a pin, of either scheme, is still found at its pinned content:
# a non-mapping ddx, stored CRLF line endings, or a missing closing delimiter.
for scheme in git sha256; do
  for broken in mapping crlf unclosed; do
    flag=; [ "$scheme" = sha256 ] && flag=--sha256
    printf -- '---\nddx:\n  id: brk\n---\n# Brk\n\noriginal\n' > "$tmp/brk.orig"
    edit='---\nddx: true\n---\n# Brk\n\nedited\n'
    case $broken in
      crlf) perl -pi -e 's/\n/\r\n/' "$tmp/brk.orig"; edit='---\r\nddx: true\r\n---\r\n# Brk\r\n'
            echo 'knowledge/brk.md -text' > "$repo/.gitattributes" ;;
      unclosed) edit='---\nddx:\n  id: brk\n--\n# Brk\n\nedited\n' ;;
    esac
    cp "$tmp/brk.orig" "$repo/knowledge/brk.md"
    printf -- '---\nddx:\n  id: DEL-005\n  links:\n    - id: brk\n      kind: informed_by\n---\n# Cites brk\n' > "$repo/publications/brk.md"
    git -C "$repo" add . && git -C "$repo" commit -q -m "brk $scheme $broken"
    uvpy "$pinner" pin "$repo/publications/brk.md" $flag >/dev/null 2>&1 && git -C "$repo" commit -qam "pin brk" || fail "pin brk ($scheme, $broken) should succeed"
    printf -- "$edit" > "$repo/knowledge/brk.md" && git -C "$repo" commit -qam "break brk"
    uvpy "$pinner" check "$repo/publications/brk.md" >"$tmp/brk.out" 2>&1
    grep -q "^ok        brk $scheme:.*source has changed" "$tmp/brk.out" && grep -q "^skipped   knowledge/brk.md" "$tmp/brk.out" \
      || fail "check should name the broken source and find it at its pinned $scheme revision ($broken):
$(cat "$tmp/brk.out")"
    rm -rf "$tmp/brk"
    uvpy "$pinner" materialize "$repo/publications/brk.md" "$tmp/brk" >/dev/null 2>&1 && cmp -s "$tmp/brk/knowledge/brk.md" "$tmp/brk.orig" \
      || fail "materialize should write the broken source's exact pinned bytes ($scheme, $broken)"
    git -C "$repo" rm -qf knowledge/brk.md publications/brk.md && rm -f "$repo/.gitattributes" && git -C "$repo" add -A && git -C "$repo" commit -q -m "drop brk"
  done
done
echo "OK: a source broken after its pin is still found"

# A bracketed filename is a literal path, never a pattern matching another file's commit.
printf -- '---\nddx:\n  id: br1\n---\n# Br1\n' > "$repo/knowledge/br1.md"
git -C "$repo" add . && git -C "$repo" commit -q -m br1
printf -- '---\nddx:\n  id: br-bracket\n---\n# Bracket\n\nbracketed\n' > "$repo/knowledge/br[1].md"
printf -- '---\nddx:\n  id: DEL-010\n  links:\n    - id: "knowledge/br[1].md"\n      kind: evaluates\n---\n# Cites br[1]\n' > "$repo/publications/br.md"
git -C "$repo" add .
cp "$repo/publications/br.md" "$tmp/br.before"
set +e; uvpy "$pinner" pin "$repo/publications/br.md" >"$tmp/br.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && cmp -s "$repo/publications/br.md" "$tmp/br.before" && grep -q "has no commit" "$tmp/br.out" \
  || fail "pin should refuse a staged, uncommitted bracketed file and write nothing (exit $rc):
$(cat "$tmp/br.out")"
br1=$(git -C "$repo" log -1 --format=%H -- knowledge/br1.md)
sed "s|kind: evaluates|kind: evaluates\n      rev: git:$br1|" "$tmp/br.before" > "$repo/publications/br.md"
set +e; uvpy "$pinner" materialize "$repo/publications/br.md" "$tmp/br-none" >"$tmp/br.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "MISSING   knowledge/br\[1\].md: .* not found at git:" "$tmp/br.out" && [ ! -e "$tmp/br-none/knowledge/br[1].md" ] \
  || fail "materialize should report a bracketed file absent at its rev as MISSING (exit $rc):
$(cat "$tmp/br.out")"
cp "$tmp/br.before" "$repo/publications/br.md"
git -C "$repo" add . && git -C "$repo" commit -q -m bracket
uvpy "$pinner" pin "$repo/publications/br.md" >"$tmp/br.out" 2>&1 || fail "pin should pin a committed bracketed file:
$(cat "$tmp/br.out")"
grep -q "rev: git:$(git -C "$repo" log -1 --format=%H -- 'knowledge/br[[]1].md')" "$repo/publications/br.md" || fail "pin should use the bracketed file's own commit"
uvpy "$pinner" materialize "$repo/publications/br.md" "$tmp/br" >/dev/null 2>&1 && cmp -s "$tmp/br/knowledge/br[1].md" "$repo/knowledge/br[1].md" \
  || fail "materialize should write the bracketed file byte-identical"
git -C "$repo" rm -qf "knowledge/br1.md" "knowledge/br[1].md" publications/br.md && git -C "$repo" commit -q -m "drop bracket"
echo "OK: bracketed filenames are literal paths"

# The document's own front matter is an input error (exit 2, no write); a path that is not tracked is missing.
for bad in 'ddx: true' 'title: [bad' 'date: 2026-02-30' $'ddx:\n  links: true' $'ddx:\n  links: false' $'ddx:\n  links: {}'; do
  printf -- '---\n%s\n---\n# X\n' "$bad" > "$repo/publications/bad.md"
  cp "$repo/publications/bad.md" "$tmp/bad.before"
  set +e; uvpy "$pinner" pin "$repo/publications/bad.md" >/dev/null 2>"$tmp/bad.err"; rc=$?; set -e
  [ "$rc" = 2 ] && grep -q "error: .*bad.md" "$tmp/bad.err" && cmp -s "$repo/publications/bad.md" "$tmp/bad.before" \
    || fail "pin on a document with front matter '$bad' should exit 2 naming it and write nothing (exit $rc)"
  case "$bad" in *links:*)
    uvpy "$validator" "$repo/publications/bad.md" --type deliverable --catalog "$repo_root/workflows" --format json >"$tmp/bad.json" || true
    uvpy -c 'import json,sys; sys.exit(0 if any(f["check"] == "links" and f["severity"] == "blocking" for f in json.load(sys.stdin)["findings"]) else 1)' <"$tmp/bad.json" \
      || fail "validate-instance should block on front matter '$bad' (ddx.links must be a list)";;
  esac
done
printf -- '---\nddx:\n  id: DEL-003\n  links:\n    - id: knowledge/missing.md\n      kind: informed_by\n---\n# X\n' > "$repo/publications/bad.md"
set +e; uvpy "$pinner" check "$repo/publications/bad.md" >"$tmp/bad.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "MISSING   knowledge/missing.md" "$tmp/bad.out" || fail "an untracked path id should be MISSING, exit 1 (exit $rc)"
rm "$repo/publications/bad.md"
echo "OK: pin input errors"

# Content pins: sha256 of the source's bytes, through a legacy target: link and a relative path.
cat > "$repo/publications/hashed.md" <<'MD'
---
ddx:
  id: DEL-004
  type: deliverable
  authoring:
    home: repo
  links:
    - target: pg-brief
      kind: informed_by
    - id: ../knowledge/plain.md
      kind: evaluates
---
# Hashed
MD
git -C "$repo" add . && git -C "$repo" commit -q -m hashed
uvpy "$pinner" pin "$repo/publications/hashed.md" --sha256 >/dev/null 2>&1 || fail "pin --sha256 should succeed"
for f in pg plain; do
  grep -q "rev: sha256:$(shasum -a 256 "$repo/knowledge/$f.md" | cut -d' ' -f1)" "$repo/publications/hashed.md" || fail "pin --sha256 should write the sha256 of knowledge/$f.md"
done
found=$(pin_findings "$repo/publications/hashed.md") || fail "validator did not report JSON"
[ -z "$found" ] || fail "a sha256-pinned deliverable should pass the publish tier, got '$found'"
uvpy "$pinner" check "$repo/publications/hashed.md" 2>/dev/null | grep -q "pg-brief sha256:.*: unchanged" || fail "check should verify an unchanged sha256 pin"
cp "$repo/knowledge/pg.md" "$tmp/pg.pinned"
git -C "$repo" commit -qam "pin by hash"
printf 'version four\n' >> "$repo/knowledge/pg.md"
git -C "$repo" commit -qam "assessment evolves again"
uvpy "$pinner" check "$repo/publications/hashed.md" 2>/dev/null | grep -q "pg-brief sha256:.*source has changed since the pin" || fail "check should report drift on a sha256 pin found in history"
rm -rf "$tmp/hashed-out"
uvpy "$pinner" materialize "$repo/publications/hashed.md" "$tmp/hashed-out" >/dev/null 2>&1 && cmp -s "$tmp/hashed-out/knowledge/pg.md" "$tmp/pg.pinned" \
  || fail "materialize should write the bytes a sha256 pin names, from history"
sed -i.bak 's/rev: sha256:[0-9a-f]*$/rev: sha256:'"$(printf '0%.0s' $(seq 64))"'/' "$repo/publications/hashed.md"
set +e; uvpy "$pinner" check "$repo/publications/hashed.md" >"$tmp/hashed.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "MISSING   pg-brief" "$tmp/hashed.out" || fail "a sha256 pin no version matches should be MISSING, exit 1 (exit $rc)"
rm -rf "$tmp/none"; set +e; uvpy "$pinner" materialize "$repo/publications/hashed.md" "$tmp/none" >/dev/null 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && [ ! -e "$tmp/none/knowledge/pg.md" ] || fail "materialize should not write a source no version matches (exit $rc)"
sed -i.bak 's/rev: sha256:0*$/rev: sha256:ABC/' "$repo/publications/hashed.md"
set +e; uvpy "$pinner" check "$repo/publications/hashed.md" >"$tmp/hashed.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "is not git:<commit> or sha256" "$tmp/hashed.out" || fail "a malformed rev should fail check (exit $rc)"
sed -i.bak 's/rev: sha256:ABC$/rev: git:1234567/' "$repo/publications/hashed.md"
cp "$repo/publications/hashed.md" "$tmp/hashed.before"
set +e; uvpy "$pinner" pin "$repo/publications/hashed.md" >"$tmp/hashed.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "is not in this clone" "$tmp/hashed.out" && cmp -s "$repo/publications/hashed.md" "$tmp/hashed.before" \
  || fail "pin should not replace a git rev whose commit is gone, since its content cannot be compared (exit $rc):
$(cat "$tmp/hashed.out")"
printf 'uncommitted\n' >> "$repo/knowledge/plain.md"
sed -i.bak '/rev: /d' "$repo/publications/hashed.md"
uvpy "$pinner" pin "$repo/publications/hashed.md" --sha256 2>&1 | grep -q "note      ../knowledge/plain.md: knowledge/plain.md has uncommitted changes; the hash includes them" \
  || fail "pin --sha256 should note that the hash includes a source's uncommitted changes"
git -C "$repo" checkout -q -- knowledge/plain.md; rm -f "$repo/publications/hashed.md.bak"
set +e; uvpy "$pinner" materialize "$repo/publications/hashed.md" --sha256 >/dev/null 2>&1; rc=$?; set -e
[ "$rc" = 2 ] && [ ! -e ./--sha256 ] || fail "materialize should reject a target that looks like an option (exit $rc)"
# A git pin left behind by a squash (the commit still exists, but not in this branch's history) is replaced.
base=$(git -C "$repo" rev-parse HEAD)
printf 'squashed away\n' >> "$repo/knowledge/plain.md" && git -C "$repo" commit -qam "to be squashed"
gone=$(git -C "$repo" rev-parse HEAD)
git -C "$repo" reset -q --soft "$base" && git -C "$repo" commit -qm "squashed"
sed -i.bak '/rev: /d' "$repo/publications/hashed.md" && rm -f "$repo/publications/hashed.md.bak"
uvpy - "$repo/publications/hashed.md" "$gone" <<'PYEOF'
import sys
path, commit = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read().replace("      kind: evaluates\n", f"      kind: evaluates\n      rev: git:{commit}\n")
open(path, "w", encoding="utf-8").write(text)
PYEOF
uvpy "$pinner" pin "$repo/publications/hashed.md" >"$tmp/hashed.out" 2>&1 && grep -q "replaces git:$gone" "$tmp/hashed.out" \
  || fail "pin should replace a git rev that a squash left out of this branch's history:
$(cat "$tmp/hashed.out")"
# After a squash that also changed the source, the orphaned pin is not re-pointed at different content.
git -C "$repo" commit -qam "repinned"
base=$(git -C "$repo" rev-parse HEAD)
printf 'edit one\n' >> "$repo/knowledge/plain.md" && git -C "$repo" commit -qam "pin target"
gone=$(git -C "$repo" rev-parse HEAD)
uvpy - "$repo/publications/hashed.md" "$gone" <<'PYEOF'
import re, sys
path, commit = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read()
text = re.sub(r"(kind: evaluates\n      rev: )git:[0-9a-f]+", rf"\g<1>git:{commit}", text)
open(path, "w", encoding="utf-8").write(text)
PYEOF
grep -q "rev: git:$gone" "$repo/publications/hashed.md" || fail "test setup: expected the plain.md pin to rewrite"
printf 'edit two\n' >> "$repo/knowledge/plain.md" && git -C "$repo" commit -qam "edit again"
git -C "$repo" reset -q --soft "$base" && git -C "$repo" commit -qm "squashed with an edit"
cp "$repo/publications/hashed.md" "$tmp/hashed.before"
set +e; uvpy "$pinner" pin "$repo/publications/hashed.md" >"$tmp/hashed.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "content differs from the source now" "$tmp/hashed.out" && cmp -s "$repo/publications/hashed.md" "$tmp/hashed.before" \
  || fail "pin must not re-point an orphaned pin at changed content (exit $rc):
$(cat "$tmp/hashed.out")"
set +e; uvpy "$pinner" check "$repo/publications/hashed.md" >"$tmp/hashed.out" 2>&1; set -e
grep -q "not in this branch's history" "$tmp/hashed.out" || fail "check should note a pin whose commit is outside this branch's history"
# Two links that pin different revisions of one file must not overwrite each other on materialize.
old=$(git -C "$repo" log --format=%H -- knowledge/pg.md | tail -1); new=$(git -C "$repo" log -1 --format=%H -- knowledge/pg.md)
printf -- '---\nddx:\n  id: DEL-007\n  links:\n    - id: pg-brief\n      kind: informed_by\n      rev: git:%s\n    - id: pg-brief\n      kind: evaluates\n      rev: git:%s\n---\n# Two\n' "$old" "$new" > "$repo/publications/two.md"
rm -rf "$tmp/two"; set +e; uvpy "$pinner" materialize "$repo/publications/two.md" "$tmp/two" >"$tmp/two.out" 2>&1; rc=$?; set -e
[ "$rc" = 1 ] && grep -q "another link pins a different revision of knowledge/pg.md" "$tmp/two.out" && grep -q "version one" "$tmp/two/knowledge/pg.md" \
  || fail "materialize should keep the first revision and fail on a conflicting one (exit $rc)"
rm "$repo/publications/two.md"
echo "OK: content pins"

# Scenario (SD-003 acceptance): Node.js vs Python. Reusable briefs live
# in an atlas repo; a client graph in another repo holds the Decision Brief and
# a publication that cites them by graph and pinned revision.
fx="$repo_root/tests/fixtures/scenario-runtime-choice"
sc="$tmp/scenario"
mkdir -p "$sc"
cp -R "$fx/atlas" "$sc/atlas"; cp -R "$fx/client" "$sc/client"
for r in atlas client; do git -C "$sc/$r" init -q; done
git -C "$sc/atlas" add . && git -C "$sc/atlas" commit -q -m "briefs"
rev="git:$(git -C "$sc/atlas" rev-parse HEAD)"
for f in atlas/technology/nodejs.md atlas/technology/python.md client/decisions/DB-001-test-decision.md client/publications/DEL-001-test-publication.md; do
  uvpy "$validator" "$sc/$f" --catalog "$repo_root/workflows" >/dev/null || fail "scenario fixture $f should validate at the default tier"
done
# Approve: unpinned cross-graph links must block, pinned ones pass.
for f in client/decisions/DB-001-test-decision.md client/publications/DEL-001-test-publication.md; do
  if uvpy "$validator" "$sc/$f" --catalog "$repo_root/workflows" --tier publish >/dev/null; then fail "$f with unpinned cross-graph links should fail at the publish tier"; fi
  uvpy - "$sc/$f" "$rev" <<'PY'
import re, sys
p, rev = sys.argv[1], sys.argv[2]
t = open(p).read()
t = re.sub(r"(kind: (?:evaluates|informed_by))(\}?)\n", lambda m: m.group(0), t)
t = re.sub(r"\{id: ([\w.-]+), graph: ([\w-]+), kind: evaluates\}", r"{id: \1, graph: \2, kind: evaluates, rev: " + rev + "}", t)
t = re.sub(r"(    - id: component-profile-[\w-]+\n      graph: [\w-]+\n      kind: informed_by\n)", r"\1      rev: " + rev + "\n", t)
open(p, "w").write(t)
PY
  uvpy "$pinner" check "$sc/$f" | grep -q "external" || fail "pin-sources should report cross-graph links as external"
done
git -C "$sc/client" add . && git -C "$sc/client" commit -q -m "pinned"
# The local DB-001 link is pinned from client history; cross-graph pins came from the atlas.
uvpy "$pinner" pin "$sc/client/publications/DEL-001-test-publication.md" >/dev/null || fail "pin should succeed"
for f in client/decisions/DB-001-test-decision.md client/publications/DEL-001-test-publication.md; do
  uvpy "$validator" "$sc/$f" --catalog "$repo_root/workflows" --tier publish >/dev/null || fail "pinned $f should validate at the publish tier"
done
# The atlas evolves; the approved publication still resolves its pinned sources.
printf '\nA later edit to the briefs.\n' >> "$sc/atlas/technology/nodejs.md"
git -C "$sc/atlas" commit -qam "briefs evolve"
git -C "$sc/atlas" show "${rev#git:}:technology/nodejs.md" | grep -q "later edit" && fail "pinned atlas revision must not contain the later edit"
git -C "$sc/atlas" show "${rev#git:}:technology/python.md" >/dev/null || fail "pinned atlas revision must resolve"
grep -q "rev: $rev" "$sc/client/publications/DEL-001-test-publication.md" || fail "publication must still carry the original pin"
echo "OK: scenario (Node.js vs Python)"

# Authority and contradictions (ADR-018, T5/T7): a profile that grants only
# advisory authority rejects a governing link; `contradicts` is informational.
authdoc() { # links-yaml
  printf -- '---\nddx:\n  id: DB-009\n  type: decision-brief\n  authoring:\n    home: repo\n  links:\n%s\n---\n\n# Links\n' "$1"
}
authdoc '    - {id: A-1, kind: contradicts}' > "$tmp/knowledge/contradicts.md"
authdoc '    - {id: B-1, graph: other-atlas, kind: evaluates, authority: governing}' > "$tmp/knowledge/governing.md"
authdoc '    - {id: B-1, graph: other-atlas, kind: evaluates, authority: advisory}' > "$tmp/knowledge/advisory.md"
authdoc '    - {id: B-1, kind: evaluates, authority: governing}' > "$tmp/docs/helix/governing-in-flow.md"
uvpy "$validator" "$tmp/knowledge/contradicts.md" --catalog "$repo_root/workflows" --format json | uvpy -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d["summary"]["blocking"]==0 and any(f["check"].endswith("contradicts") and f["severity"]=="info" for f in d["findings"]) else 1)' \
  || fail "contradicts must be surfaced as info and never block"
uvpy "$validator" "$tmp/knowledge/advisory.md" --catalog "$repo_root/workflows" >/dev/null || fail "an advisory cross-graph link should validate"
if uvpy "$validator" "$tmp/knowledge/governing.md" --catalog "$repo_root/workflows" >/dev/null; then fail "a governing cross-graph link must fail under an advisory-only profile"; fi
{ uvpy "$validator" "$tmp/docs/helix/governing-in-flow.md" --catalog "$repo_root/workflows" --format json || true; } | uvpy -c 'import json,sys; d=json.load(sys.stdin); sys.exit(1 if any(f["check"].startswith("links.") and f["severity"]=="blocking" for f in d["findings"]) else 0)' \
  || fail "positional authority inside a software-delivery flow must be unchanged"
authdoc '    - {target: A-1, kind: informed_by}' > "$tmp/knowledge/target.md"
{ uvpy "$validator" "$tmp/knowledge/target.md" --catalog "$repo_root/workflows" --format json || true; } | uvpy -c 'import json,sys; d=json.load(sys.stdin); f=d["findings"]; sys.exit(0 if any(x["check"]=="links.0.target" and x["severity"]=="warning" for x in f) and not any(x["check"].startswith("links.") and x["severity"]=="blocking" for x in f) else 1)' \
  || fail "a legacy target: link should be read as id: with a warning, not rejected"
printf -- '---\nddx: true\n---\n# DB-010\n' > "$tmp/knowledge/ddx-bool.md"
{ uvpy "$validator" "$tmp/knowledge/ddx-bool.md" --catalog "$repo_root/workflows" --type decision-brief --format json || true; } | uvpy -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if any(x["check"]=="frontmatter.ddx" for x in d["findings"]) else 1)' \
  || fail "a ddx: that is not a mapping should be a finding, not a crash"
authdoc '    - {id: "", target: A-1, kind: informed_by}' > "$tmp/knowledge/empty-id.md"
{ uvpy "$validator" "$tmp/knowledge/empty-id.md" --catalog "$repo_root/workflows" --format json || true; } | uvpy -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if any(x["check"]=="links.0" and x["severity"]=="blocking" for x in d["findings"]) else 1)' \
  || fail "an explicit empty id must not fall back to target:"
printf -- '---\nddx:\n  id: DB-011\n  links: true\n---\n# DB-011\n' > "$tmp/knowledge/links-bool.md"
{ uvpy "$validator" "$tmp/knowledge/links-bool.md" --catalog "$repo_root/workflows" --type decision-brief --format json || true; } | uvpy -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if any(x["check"]=="links" and x["severity"]=="blocking" for x in d["findings"]) else 1)' \
  || fail "ddx.links that is not a list should be a blocking finding, not a crash"
printf -- '---\ndate: 2026-02-30\n---\n# X\n' > "$tmp/knowledge/bad-date.md"
set +e; uvpy "$validator" "$tmp/knowledge/bad-date.md" --catalog "$repo_root/workflows" --type decision-brief >/dev/null 2>"$tmp/bad-date.err"; rc=$?; set -e
[ "$rc" = 2 ] && grep -q "front matter is not valid YAML" "$tmp/bad-date.err" || fail "invalid front matter should be a named input error, exit 2 (exit $rc)"
echo "OK: authority and contradictions"

# Service offering: each selected type's example, at the path the profile gives it, is clean at both
# tiers. Unlike an atlas flow, incomplete content blocks at the default tier too.
offering="$tmp/offering"
mkdir -p "$offering"
printf 'flows:\n  - id: offering\n    profile: service-offering\n    root: docs/offering/\n' > "$offering/.helix.yml"
uvpy - "$repo_root" "$offering/docs/offering" <<'PY' || fail "the service-offering profile should place every type it selects"
import re, shutil, sys
from pathlib import Path
import yaml
root, out = Path(sys.argv[1]), Path(sys.argv[2])
profile = yaml.safe_load((root / "workflows/profiles/service-offering.yml").read_text())
assert set(profile["locations"]) == set(profile["types"]), "every selected type needs a location"
for type_id, location in profile["locations"].items():
    # A runbook in this flow covers one procedure, not a deployed system.
    name = "example-procedure.md" if type_id == "runbook" else "example.md"
    [example] = (root / "workflows/activities").glob(f"*/artifacts/{type_id}/{name}")
    target = out / re.sub(r"\{[^}]+\}", "1", location)
    assert not target.exists(), f"{type_id}: location collides with another type"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(example, target)
PY
placed=0
while IFS= read -r doc; do
  for tier in default publish; do
    # Publishing a deliverable needs pinned sources, which the example does not have.
    case "$tier:$doc" in publish:*/deliverables/*) continue ;; esac
    uvpy "$validator" "$doc" --catalog "$repo_root/workflows" --tier "$tier" >"$tmp/offering.out" 2>&1 \
      || fail "${doc#"$offering"/} should validate at the $tier tier:
$(cat "$tmp/offering.out")"
    grep -q "links\." "$tmp/offering.out" && fail "${doc#"$offering"/} uses a link kind the profile does not accept:
$(cat "$tmp/offering.out")"
  done
  placed=$((placed + 1))
done < <(find "$offering/docs/offering" -name '*.md' | sort)
[ "$placed" -eq 15 ] || fail "expected 15 service-offering documents, validated $placed"
offering_case() {  # document, sed expression, expected finding regex
  sed "$2" "$offering/docs/offering/$1" >"$offering/docs/offering/case.md"
  if uvpy "$validator" "$offering/docs/offering/case.md" --catalog "$repo_root/workflows" >"$tmp/offering.out" 2>&1; then fail "$1 case /$2/ should block"; fi
  grep -Eq "$3" "$tmp/offering.out" || fail "$1 case /$2/ should report /$3/:
$(cat "$tmp/offering.out")"
}
offering_case define/offering-definition.md 's/^## Boundaries$/## Edges/' "BLOCKING +required_sections\.boundaries "
offering_case define/scope-catalog.md 's/SVC-/Item /g' "BLOCKING +pattern_checks\.0 "
offering_case design/pricing-model.md 's/^## Cost to Serve$/## Cost/' "BLOCKING +required_sections\.cost_to_serve "
offering_case operate/runbooks/1.md '/^  scope: procedure$/d' "BLOCKING +required_sections\.alert_triage "
offering_case operate/runbooks/1.md 's/^## If a Step Fails$/## Problems/' "BLOCKING +required_sections\.if_a_step_fails "
offering_case pilot/pilot-plan.md 's/^## Results and Decision$/## Outcome/' "BLOCKING +required_sections\.results_and_decision "
offering_case launch/go-to-market-plan.md 's/^## Onboarding Capacity$/## Capacity/' "BLOCKING +required_sections\.onboarding_capacity "
# Uncommenting the template's scope line must give frontmatter the validator can read.
sed 's/^  # scope: procedure/  scope: procedure/' "$repo_root/workflows/activities/05-deploy/artifacts/runbook/template.md" >"$offering/docs/offering/case.md"
grep -q '^  scope: procedure' "$offering/docs/offering/case.md" || fail "the runbook template should offer the procedure scope"
uvpy "$validator" "$offering/docs/offering/case.md" --catalog "$repo_root/workflows" --type runbook >"$tmp/offering.out" 2>&1 || fail "the runbook template at procedure scope should be readable and have its sections:
$(cat "$tmp/offering.out")"
offering_case pilot/pilot-plan.md 's/^# Pilot Plan:.*/# Pilot Plan: TBD/' "BLOCKING +placeholder "
echo "OK: service offering"
