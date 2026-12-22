#!/usr/bin/env bash
# Exercise skills/helix/scripts/validate-instance.py against catalog examples
# (expect exit 0) and a deliberately broken PRD fixture (expect exit 1 with
# specific check ids).
set -euo pipefail

. "$(dirname "${BASH_SOURCE[0]}")/../scripts/lib/uvpy.sh"

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
uvpy "$repo_root/tests/test_document_history.py"
uvpy "$repo_root/tests/test_living_documents.py"
validator="$repo_root/skills/helix/scripts/validate-instance.py"
fixtures="$repo_root/tests/fixtures/validate-instance"
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

fail() { echo "FAIL: $*" >&2; exit 1; }

# Every catalog example must satisfy its own type's validation block and
# resolve to the type whose directory it lives in.
count=0
for path in "$repo_root"/workflows/activities/*/artifacts/*/example*.md; do
  type_id="$(basename "$(dirname "$path")")"
  rel="${path#"$repo_root"/workflows/activities/}"
  uvpy "$validator" "$path" >"$tmpdir/out" 2>&1 \
    || fail "$rel should validate cleanly:
$(cat "$tmpdir/out")"
  grep -q "type=$type_id " "$tmpdir/out" \
    || fail "$rel should resolve to type $type_id:
$(cat "$tmpdir/out")"
  count=$((count + 1))
done
[ "$count" -ge 50 ] || fail "expected to validate every catalog example, ran $count"

# Optional UX sections: each fixture fills its type's optional sections and must validate.
ux=0
for path in "$fixtures"/ux/*.md; do
  type_id="$(basename "$path" .md)"
  uvpy "$validator" "$path" --catalog "$repo_root/workflows" >"$tmpdir/out" 2>&1 \
    || fail "ux/$type_id.md should validate cleanly:
$(cat "$tmpdir/out")"
  grep -q "type=$type_id " "$tmpdir/out" || fail "ux/$type_id.md should resolve to type $type_id"
  ux=$((ux + 1))
done
[ "$ux" -eq 9 ] || fail "expected 9 optional-section fixtures, ran $ux"

# Broken PRD: missing required section, leftover placeholder, failed catalog regex.
if uvpy "$validator" "$fixtures/broken-prd.md" --catalog "$repo_root/workflows" >"$tmpdir/broken.out" 2>&1; then
  fail "broken-prd.md should exit 1"
fi
for check in required_sections.success_criteria placeholder pattern_checks.0; do
  grep -Eq "^BLOCKING +$check " "$tmpdir/broken.out" \
    || fail "broken-prd.md output should contain blocking check '$check':
$(cat "$tmpdir/broken.out")"
done

if uvpy "$validator" "$fixtures/empty-risk-register.md" --catalog "$repo_root/workflows" >"$tmpdir/risk.out" 2>&1; then
  fail "empty-risk-register.md should exit 1"
fi
grep -Eq "^BLOCKING +required_fields.owner " "$tmpdir/risk.out" \
  || fail "empty-risk-register.md should block on required_fields.owner:
$(cat "$tmpdir/risk.out")"

for fx in nonid-heading-risk-register fenced-heading-risk-register; do
  uvpy "$validator" "$fixtures/$fx.md" --catalog "$repo_root/workflows" >"$tmpdir/$fx.out" 2>&1 || true
  grep -Eq "^BLOCKING +required_fields.risk_id " "$tmpdir/$fx.out" \
    || fail "$fx.md should block on required_fields.risk_id:
$(cat "$tmpdir/$fx.out")"
done

rc=0
uvpy "$validator" "$fixtures/heading-risk-register.md" --catalog "$repo_root/workflows" >"$tmpdir/risk-heading.out" 2>&1 || rc=$?
[ "$rc" -le 1 ] || fail "heading-risk-register.md crashed the validator (exit $rc):
$(cat "$tmpdir/risk-heading.out")"
if grep -Eq "^BLOCKING +required_fields\\." "$tmpdir/risk-heading.out"; then
  fail "heading-risk-register.md should satisfy every declared required field:
$(cat "$tmpdir/risk-heading.out")"
fi

mkcatalog() {
  local dir="$tmpdir/catalog/activities/01-frame/artifacts/$1"
  mkdir -p "$dir"
  printf '# Demo\n\n## Notes\n' >"$dir/template.md"
  printf 'artifact:\n  id: %s\n  name: Demo\noutput:\n  format: markdown\n%s' "$1" "$2" >"$dir/meta.yml"
}
mkcatalog empty-demo 'validation: {}
'
mkcatalog skip-demo 'validation:
  required_sections:
    - notes
  automated_checks:
    - check: unique_ids
      type: unique_constraint
      field: widget_id
      severity: blocking
'
for type_id in empty-demo skip-demo; do
  printf -- '---\nddx:\n  id: DEMO-1\n  type: %s\n  authoring:\n    home: repo\n---\n# Demo\n\n## Notes\n\nBody.\n' "$type_id" >"$tmpdir/$type_id.md"
done
if uvpy "$validator" "$tmpdir/empty-demo.md" --catalog "$tmpdir/catalog" >"$tmpdir/empty.out" 2>&1; then
  fail "a type with no required_sections and no required_fields should exit 1"
fi
grep -Eq "^BLOCKING +catalog.required " "$tmpdir/empty.out" \
  || fail "an empty declaration should block on catalog.required:
$(cat "$tmpdir/empty.out")"
uvpy "$validator" "$tmpdir/skip-demo.md" --catalog "$tmpdir/catalog" >"$tmpdir/skip.out" 2>&1 \
  || fail "a skipped constraint should only warn by default:
$(cat "$tmpdir/skip.out")"
grep -Eq "^WARNING +unique_ids " "$tmpdir/skip.out" \
  || fail "a skipped constraint should warn by default:
$(cat "$tmpdir/skip.out")"
if uvpy "$validator" "$tmpdir/skip-demo.md" --catalog "$tmpdir/catalog" --tier publish >"$tmpdir/skip-publish.out" 2>&1; then
  fail "a skipped constraint should exit 1 at the publish tier"
fi
grep -Eq "^BLOCKING +unique_ids " "$tmpdir/skip-publish.out" \
  || fail "a skipped constraint should block at the publish tier:
$(cat "$tmpdir/skip-publish.out")"

# JSON output carries the same findings and a summary.
uvpy - "$validator" "$fixtures/broken-prd.md" <<'PYEOF' || fail "json output shape is wrong"
import json, subprocess, sys
proc = subprocess.run([sys.executable, sys.argv[1], sys.argv[2], "--format", "json"], capture_output=True, text=True)
data = json.loads(proc.stdout)
assert proc.returncode == 1, proc.returncode
assert data["type"] == "prd" and data["catalog"] and data["instance"], data
checks = {f["check"] for f in data["findings"] if f["severity"] == "blocking"}
assert {"required_sections.success_criteria", "placeholder", "pattern_checks.0"} <= checks, checks
assert data["summary"]["blocking"] == len([f for f in data["findings"] if f["severity"] == "blocking"]) >= 3, data["summary"]
assert all(f["check"] == "placeholder" and f["line"] for f in data["findings"] if f["check"] == "placeholder"), "placeholder findings need a line"
PYEOF

# Unresolvable type is a usage error (exit 2), not a validation failure.
printf -- '---\nddx:\n  id: X-1\n  authoring:\n    home: repo\n---\n# untyped\n' >"$tmpdir/untyped.md"
if uvpy "$validator" "$tmpdir/untyped.md" --catalog "$repo_root/workflows" >"$tmpdir/untyped.out" 2>&1; then
  fail "untyped instance should not validate"
fi
grep -q "could not resolve the artifact type" "$tmpdir/untyped.out" \
  || fail "untyped instance should report an unresolvable type"

# --type resolves it; the near-empty document then fails on required_sections.
uvpy "$validator" "$tmpdir/untyped.md" --catalog "$repo_root/workflows" --type prd >"$tmpdir/typed.out" 2>&1 && \
  fail "--type prd on an empty document should still fail required_sections"
grep -q "type=prd " "$tmpdir/typed.out" || fail "--type should select the prd type"

# Prose audit (workflows/voice.yml limits and phrase lists; workflows/references/writing-pass.md).
# A type people read (`prose.audience: human`: a deliverable, a decision brief, release notes,
# a status report) is audited, and its example meets its voice profile; other types are not. Guide pages are checked by documentor
# (tests/validate-publish.sh).
audited=0
for path in "$repo_root"/workflows/activities/*/artifacts/*/example*.md; do
  grep -q "audience: human" "$(dirname "$path")/meta.yml" || continue
  audited=$((audited + 1))
  rel="${path#"$repo_root"/workflows/activities/}"
  uvpy "$validator" "$path" --strict-prose >"$tmpdir/strict.out" 2>&1 \
    || fail "$rel should meet its voice profile's prose rules:
$(grep 'prose\.' "$tmpdir/strict.out")"
done
[ "$audited" -ge 1 ] || fail "expected the examples of types people read to be audited, ran $audited"

# A breach is a warning by default and blocking with --strict-prose; a quoted phrase and a
# generated block are not read.
prose="$tmpdir/prose.md"
cp "$repo_root/workflows/activities/06-iterate/artifacts/deliverable/example.md" "$prose"
{
  printf '\nThis document serves as the guide, and her token is checked when the gateway and the store and the queue and the cache and the scheduler and the worker and the index all agree on the same request at the same time.\n'
  printf '\nWrite "is", not "serves as".\n'
  printf '\n<!-- architecture-view: context -->\nThis document serves as a generated block.\n<!-- /architecture-view -->\n'
} >>"$prose"
uvpy "$validator" "$prose" --catalog "$repo_root/workflows" >"$tmpdir/prose.out" 2>&1 \
  || fail "prose findings should be warnings without --strict-prose:
$(cat "$tmpdir/prose.out")"
for check in prose.sentence; do
  grep -Eq "^WARNING +$check " "$tmpdir/prose.out" || fail "expected warning $check:
$(cat "$tmpdir/prose.out")"
done
for phrase in '"this document"' '"serves as"' '"her"'; do
  grep -F "prose.avoid  $phrase" "$tmpdir/prose.out" >/dev/null || fail "expected avoided phrase $phrase:
$(cat "$tmpdir/prose.out")"
done
[ "$(grep -cF 'prose.avoid  "serves as"' "$tmpdir/prose.out")" -eq 1 ] \
  || fail "a quoted phrase and a generated block must not be matched:
$(cat "$tmpdir/prose.out")"
if uvpy "$validator" "$prose" --catalog "$repo_root/workflows" --strict-prose >"$tmpdir/strict.out" 2>&1; then
  fail "--strict-prose should make prose findings blocking"
fi
grep -Eq "^BLOCKING +prose\.sentence " "$tmpdir/strict.out" || fail "--strict-prose should report blocking prose.sentence"

# An agent-read type (an ADR) is not audited; a project's .helix.yml can make findings blocking and
# list paths to skip.
project="$tmpdir/project"
mkdir -p "$project/docs/helix/02-design/adr" "$project/docs/helix/04-build"
decided="$project/docs/helix/02-design/adr/ADR-900-decided.md"
sed 's/^  id: \(.*\)$/  id: \1\
  status: accepted/' "$repo_root/workflows/activities/02-design/artifacts/adr/example.md" >"$decided"
grep -q "^  status: accepted$" "$decided" || fail "test setup: could not mark the ADR accepted"
printf '\nThis document serves as a record that is decided and will not be rewritten by anyone at all for any reason whatsoever in any case.\n' >>"$decided"
uvpy "$validator" "$decided" --catalog "$repo_root/workflows" --strict-prose >"$tmpdir/decided.out" 2>&1 \
  || fail "an agent-read type should not be audited:
$(cat "$tmpdir/decided.out")"
grep -q "prose\." "$tmpdir/decided.out" && fail "an agent-read type produced prose findings"
cp "$prose" "$project/docs/helix/02-design/overview.md"
printf 'prose:\n  strict: true\n  exempt:\n    - "docs/helix/04-build/*"\n' >"$project/.helix.yml"
if uvpy "$validator" "$project/docs/helix/02-design/overview.md" --catalog "$repo_root/workflows" --type deliverable >"$tmpdir/project.out" 2>&1; then
  fail ".helix.yml prose.strict should make findings blocking"
fi
cp "$prose" "$project/docs/helix/04-build/log.md"
uvpy "$validator" "$project/docs/helix/04-build/log.md" --catalog "$repo_root/workflows" --type deliverable >"$tmpdir/exempt.out" 2>&1
grep -q "prose\." "$tmpdir/exempt.out" && fail "a path listed in .helix.yml prose.exempt should not be audited"

# Visual blocks (workflows/references/visuals.md): a well-formed block and a source reference pass; a
# missing or repeated id, a form outside its kind, and a missing question block; a kind and form the
# type does not list warn.
visuals="$tmpdir/ADR-901-visuals.md"
cp "$repo_root/workflows/activities/02-design/artifacts/adr/example.md" "$visuals"
cat >>"$visuals" <<'MD'

```visual id=store-options
kind: comparison
form: matrix
question: Which store holds the session, and why?
```

```visual id=store-from-model
source: architecture-model.toml#deployment
```

```mermaid
%% id: store-context
flowchart LR
  a --> b
```
MD
uvpy "$validator" "$visuals" --catalog "$repo_root/workflows" >"$tmpdir/visuals.out" 2>&1 \
  || fail "well-formed visual blocks should pass:
$(cat "$tmpdir/visuals.out")"
grep -q "visual\." "$tmpdir/visuals.out" && fail "well-formed visual blocks produced findings:
$(cat "$tmpdir/visuals.out")"
# Literal samples inside an outer fence (longer backticks or tildes) are text, not visuals: a repeated
# or invalid sample beside the real figures above passes.
# umf.visual 1.5.0 flow/architecture is accepted cleanly on Architecture instances.
arch_visual="$tmpdir/architecture-flow.md"
cp "$repo_root/workflows/activities/02-design/artifacts/architecture/example.md" "$arch_visual"
cat >>"$arch_visual" <<'MD'

```visual id=endstate-architecture
source: architecture-model.toml#deployment
kind: flow
form: architecture
question: How do the system's tiers, boundaries, invariants, and flows fit together?
```
MD
uvpy "$validator" "$arch_visual" --catalog "$repo_root/workflows" --type architecture >"$tmpdir/arch-flow.out" 2>&1 \
  || fail "flow/architecture visual block on architecture should pass:
$(cat "$tmpdir/arch-flow.out")"
grep -q "visual\." "$tmpdir/arch-flow.out" && fail "flow/architecture visual block on architecture produced findings:
$(cat "$tmpdir/arch-flow.out")"
literal="$tmpdir/ADR-902-literal.md"
cp "$visuals" "$literal"
cat >>"$literal" <<'MD'

````markdown
```visual id=example
kind: comparison
form: matrix
question: Which store?
```
````

````markdown
```visual id=example
kind: flow
form: matrix
```
````

~~~markdown
```visual id=store-options
kind: comparison
form: matrix
question: Which store?
```

```mermaid
%% id: store-context
flowchart LR
  a --> b
```
~~~
MD
uvpy "$validator" "$literal" --catalog "$repo_root/workflows" >"$tmpdir/literal.out" 2>&1 \
  || fail "literal visual samples inside an outer fence should pass:
$(cat "$tmpdir/literal.out")"
grep -q "visual\." "$tmpdir/literal.out" && fail "literal visual samples inside an outer fence produced findings:
$(cat "$tmpdir/literal.out")"
cat >>"$visuals" <<'MD'

```visual
kind: flow
form: network
question: What connects?
```

```visual id=store-options
kind: flow
form: matrix
question: What connects?
```

```visual id=Bad_Id
kind: state
form: machine
```

```visual id=unlisted-flow
kind: flow
form: network
question: What does the store touch?
```

```mermaid
%% id: store-context
flowchart LR
  c --> d
```
MD
if uvpy "$validator" "$visuals" --catalog "$repo_root/workflows" >"$tmpdir/visuals.out" 2>&1; then
  fail "malformed visual blocks should block"
fi
for expected in "BLOCKING +visual\.id .*needs .id=" "BLOCKING +visual\.id .*'store-options' is used twice" \
                "BLOCKING +visual\.form .*flow has the forms" "BLOCKING +visual\.id .*'Bad_Id'" \
                "BLOCKING +visual\.question " "WARNING +visual\.unlisted .*flow/network" \
                "BLOCKING +visual\.id .*'store-context' is used twice"; do
  grep -Eq "$expected" "$tmpdir/visuals.out" || fail "expected /$expected/:
$(cat "$tmpdir/visuals.out")"
done

# Structured blocks: an assessment's `assessment:` and a paper's `recommendations:` are checked for
# shape, and assessment-tables.py keeps the Markdown tables equal to them.
tables="$repo_root/skills/helix/scripts/assessment-tables.py"
sb="$tmpdir/structured"
mkdir -p "$sb"
cp "$repo_root/workflows/activities/00-discover/artifacts/criteria.yml" "$sb/"
ta_src="$repo_root/workflows/activities/00-discover/artifacts/technology-assessment/example.md"
pp_src="$repo_root/workflows/activities/00-discover/artifacts/position-paper/example.md"
cp "$ta_src" "$sb/TA-001.md"  # the assessment the paper's weights are checked against
expect_block() {  # file, sed expression, expected finding regex
  local file="$sb/case.md" src="$1"; shift
  sed "$1" "$src" >"$file"
  if uvpy "$validator" "$file" --catalog "$repo_root/workflows" ${TIER:-} >"$tmpdir/case.out" 2>&1; then
    fail "structured case /$1/ should block:
$(cat "$tmpdir/case.out")"
  fi
  ! grep -q Traceback "$tmpdir/case.out" || fail "structured case /$1/ crashed instead of reporting:
$(cat "$tmpdir/case.out")"
  grep -Eq "$2" "$tmpdir/case.out" || fail "structured case /$1/ should report /$2/:
$(cat "$tmpdir/case.out")"
}
expect_block "$ta_src" '/subject: component-profile-python-reusable, finding: Brief section Capabilities/d' "BLOCKING +assessment\.ratings .*no rating or gap"
expect_block "$ta_src" 's/criteria: \[script-distribution, text-and-file-handling, dependency-isolation\]/criteria: [script-distribution, text-and-file-handling, speed]/' "BLOCKING +assessment\.criteria .*'speed' is not in criteria.yml"
expect_block "$ta_src" 's/- {id: component-profile-python-reusable, label: Python}/- {id: component-profile-go-reusable, label: Go}/' "BLOCKING +assessment\.subjects .*'component-profile-go-reusable' is not linked"
expect_block "$ta_src" 's/gap: Unknown (not in the brief)}$/gap: Unknown, finding: Both}/' "BLOCKING +assessment\.ratings\.[0-9]+ .*exactly one of"
expect_block "$pp_src" 's/stance: conditional/stance: favourite/' "BLOCKING +recommendations\.0 .*stance must be one of"
expect_block "$pp_src" 's/    review_by: 2027-02-06/    review_by: 2026-01-01/' "BLOCKING +recommendations\.0 .*review_by. is after"
expect_block "$pp_src" 's/    since: 2026-11-06/    since: 2026-11-06\n    approved_by: Someone/' "BLOCKING +recommendations\.0 .*together or not at all"
expect_block "$pp_src" 's/, kind: supported_by, rev: example}$/, kind: informed_by, rev: example}/' "BLOCKING +recommendations\.0 .*linked as supported_by"
expect_block "$pp_src" '/    conditions: /d' "BLOCKING +recommendations\.0 .*conditional stance states its conditions"
# a stance outside a position paper, and a criteria block outside an assessment
expect_block "$ta_src" 's/^assessment:/recommendations: []\nassessment:/' "BLOCKING +recommendations\.placement "
expect_block "$pp_src" 's/^recommendations:/assessment: {}\nrecommendations:/' "BLOCKING +assessment\.placement "

# Weights: a paper says how much a criterion counts on a three-step scale, only for a criterion a
# supported_by assessment has a finding for. A weight is a judgement, so an assessment and
# criteria.yml may not carry one. Limits of the Position holds the table of when the other option wins.
expect_block "$pp_src" 's/    weight: decisive/    weight: 5/' "BLOCKING +weights\.0 .*one of decisive, important, minor"
expect_block "$pp_src" 's/  - criterion: dependency-isolation/  - criterion: speed/' "BLOCKING +weights\.1 .*'speed' is not in criteria.yml"
expect_block "$pp_src" 's/  - criterion: dependency-isolation/  - criterion: script-distribution/' "BLOCKING +weights\.1 .*has a finding for 'script-distribution'"
expect_block "$pp_src" 's/  - criterion: dependency-isolation/  - criterion: text-and-file-handling/' "BLOCKING +weights\.1 .*weighted twice"
expect_block "$pp_src" '/    reason: Tooling scripts here/d' "BLOCKING +weights\.1 .*reason. in one line"
expect_block "$pp_src" 's/^weights:$/weights: []\nunused:/' "BLOCKING +weights\.shape "
expect_block "$pp_src" 's/- {id: TA-001, kind: supported_by, rev: example}/- {id: TA-001, kind: evaluates, rev: example}/' "BLOCKING +weights\.0 .*no assessment linked as supported_by has a finding"
expect_block "$ta_src" 's/^assessment:/weights: []\nassessment:/' "BLOCKING +weights\.placement "
expect_block "$ta_src" 's/^  ratings:$/  weights: []\n  ratings:/' "BLOCKING +assessment\.weights "
expect_block "$ta_src" 's/finding: Brief section Technology and Operations}$/finding: Brief section Technology and Operations, weight: decisive}/' "BLOCKING +assessment\.weights "
printf '    weight: decisive\n' >>"$sb/criteria.yml"
expect_block "$pp_src" 's/^$/&/' "BLOCKING +catalogue .*'dependency-isolation' carries a weight"
cp "$repo_root/workflows/activities/00-discover/artifacts/criteria.yml" "$sb/"
expect_block "$pp_src" 's/^| Condition | Option that wins | Evidence |$/| Condition | Evidence |/' "BLOCKING +limits_table .*columns"
expect_block "$pp_src" '/^| The repository.s existing runtime is Node.js /d; /^| A script needs a library /d' "BLOCKING +limits_table .*at least one row"
# A paper with no Limits table predates it: a warning at either tier, so it still publishes.
sed '/^| Condition | Option that wins | Evidence |$/,/^| A script needs a library /d' "$pp_src" >"$sb/nolimits.md"
grep -q 'Option that wins' "$sb/nolimits.md" && fail "test setup: the Limits table was not removed"
uvpy "$validator" "$sb/nolimits.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 \
  && grep -Eq "^WARNING +limits_table .*no table" "$tmpdir/case.out" || fail "a paper with no Limits table should warn and pass at the default tier:
$(cat "$tmpdir/case.out")"
# (the example's pins are placeholders, so it cannot pass the publish tier; the Limits finding must still be a warning there)
uvpy "$validator" "$sb/nolimits.md" --catalog "$repo_root/workflows" --tier publish >"$tmpdir/case.out" 2>&1 || true
grep -Eq "^WARNING +limits_table .*no table" "$tmpdir/case.out" && ! grep -Eq "^BLOCKING +limits_table" "$tmpdir/case.out" \
  || fail "a paper with no Limits table should only warn about it at the publish tier:
$(cat "$tmpdir/case.out")"
rm -f "$sb/nolimits.md"
sed '/^recommendations:$/,/^weights:$/{/^weights:$/!d;}' "$pp_src" >"$sb/weightsonly.md"
grep -q '^recommendations:' "$sb/weightsonly.md" && fail "test setup: recommendations were not removed"
uvpy "$tables" "$sb/weightsonly.md" >"$tmpdir/tables.out" 2>&1 || fail "a paper with weights and no recommendations should generate its Decision Criteria table:
$(cat "$tmpdir/tables.out")"
sed 's/^| Dependency isolation | Minor |/| Dependency isolation | Decisive |/' "$pp_src" >"$sb/wdrift.md"
if uvpy "$tables" "$sb/wdrift.md" >"$tmpdir/tables.out" 2>&1; then fail "a drifted Decision Criteria table should fail assessment-tables.py"; fi
uvpy "$tables" --write "$sb/wdrift.md" >/dev/null && cmp -s "$sb/wdrift.md" "$pp_src" \
  || fail "assessment-tables.py --write should restore the Decision Criteria table"
rm -f "$sb/weightsonly.md" "$sb/wdrift.md"

# Views: with a views.yml beside criteria.yml, a criterion's `view:` must name a view in it; one id
# or a list. Without views.yml a `view:` is not checked.
sed 's/^    concern: none$/    concern: none\n    view: finance/' "$repo_root/workflows/activities/00-discover/artifacts/criteria.yml" >"$sb/criteria.yml"
uvpy "$validator" "$sb/TA-001.md" --catalog "$repo_root/workflows" >/dev/null 2>&1 || fail "a view: without views.yml should not be checked"
printf 'views:\n  - {id: finance, label: Finance}\n  - {id: apps-dev, label: Apps Dev}\n' >"$sb/views.yml"
uvpy "$validator" "$sb/TA-001.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 || fail "a view named in views.yml should validate:
$(cat "$tmpdir/case.out")"
sed -i.bak 's/^    view: finance$/    view: [finance, apps-dev]/' "$sb/criteria.yml"
uvpy "$validator" "$sb/TA-001.md" --catalog "$repo_root/workflows" >/dev/null 2>&1 || fail "a list of views named in views.yml should validate"
printf 'views:\n  - {id: apps-dev, label: Apps Dev}\n' >"$sb/views.yml"
expect_block "$ta_src" 's/^$/&/' "BLOCKING +catalogue .*names view 'finance', which is not in views.yml"
printf 'views:\n  - apps-dev\n' >"$sb/views.yml"
expect_block "$ta_src" 's/^$/&/' "BLOCKING +catalogue .*views.yml needs a .views:. list"
rm -f "$sb/views.yml" "$sb/criteria.yml.bak"
cp "$repo_root/workflows/activities/00-discover/artifacts/criteria.yml" "$sb/"

# Malformed shapes are findings, never tracebacks; the table tool refuses a malformed block.
expect_block "$ta_src" 's/^  subjects:$/  subjects:\n    - nodejs/' "BLOCKING +assessment\.shape .*subjects"
expect_block "$ta_src" 's/^  criteria: \[.*\]$/  criteria: 5/' "BLOCKING +assessment\.shape .*criteria"
expect_block "$ta_src" 's/^  criteria: \[.*\]$/  criteria: script-distribution/' "BLOCKING +assessment\.shape .*criteria"
expect_block "$ta_src" 's/^assessment:$/assessment:\n  comparison: [x]/' "BLOCKING +assessment\.shape .*comparison"
expect_block "$ta_src" 's/- {id: component-profile-python-reusable, label: Python}/- {id: component-profile-nodejs-reusable, label: Node.js}/' "BLOCKING +assessment\.subjects .*listed twice"
expect_block "$ta_src" 's/    - {id: component-profile-nodejs-reusable, kind: evaluates, rev: example}/    - {kind: evaluates}/' "BLOCKING +assessment\.subjects "
expect_block "$ta_src" 's/finding: Brief section Capabilities}$/finding: "two\\n\\nlines"}/' "BLOCKING +assessment\.ratings\.[0-9]+ .*one line"
expect_block "$pp_src" 's/subject: component-profile-python-reusable/subject: [a]/' "BLOCKING +recommendations\.0 .*string .subject"
expect_block "$pp_src" 's/stance: conditional/stance: [a]/' "BLOCKING +recommendations\.0 .*stance must be one of"
expect_block "$pp_src" 's/based_on: \[{assessment: TA-001, criteria: \[text-and-file-handling\]}\]/based_on: [TA-001]/' "BLOCKING +recommendations\.0 .*linked as supported_by"
expect_block "$pp_src" 's/    since: 2026-11-06/    since: 20261106/' "BLOCKING +recommendations\.0 .*YYYY-MM-DD"
# Pins are required at the publish tier only; cited criteria need a catalogue.
cp "$pp_src" "$sb/pinless.md"; sed -i.bak 's/- {id: TA-001, kind: supported_by, rev: example}/- {id: TA-001, kind: supported_by}/' "$sb/pinless.md"
uvpy "$validator" "$sb/pinless.md" --catalog "$repo_root/workflows" >/dev/null 2>&1 || fail "a paper without a pin should validate at the default tier"
TIER="--tier publish" expect_block "$sb/pinless.md" 's/^$/&/' "BLOCKING +recommendations\.0 .*needs a pinned rev"
nocat="$tmpdir/nocatalogue"; mkdir -p "$nocat"; touch "$nocat/.helix.yml"; cp "$pp_src" "$nocat/PP-001.md"
uvpy "$validator" "$nocat/PP-001.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 && fail "cited criteria without criteria.yml should block"
grep -Eq "BLOCKING +recommendations\.0 .*does not have" "$tmpdir/case.out" || fail "expected the missing-catalogue finding:
$(cat "$tmpdir/case.out")"
# A catalogue entry without a label is a finding, not a KeyError in the table tool.
printf 'criteria:\n  - id: script-distribution\n' >"$sb/criteria.yml"
expect_block "$ta_src" 's/^$/&/' "BLOCKING +catalogue .*string .id. and .label"
if uvpy "$tables" "$ta_src" >"$tmpdir/tables.out" 2>&1; then :; fi
cp "$repo_root/workflows/activities/00-discover/artifacts/criteria.yml" "$sb/"

# A pipe in a finding is escaped on write and the table stays well formed.
sed 's/finding: Brief section Capabilities}$/finding: "a | b"}/' "$ta_src" >"$sb/pipe.md"
uvpy "$tables" --write "$sb/pipe.md" >/dev/null || fail "writing a finding with a pipe should succeed"
grep -Fq '| Text and file handling | a \| b | a \| b |' "$sb/pipe.md" || fail "a pipe in a finding should be escaped in the table:
$(grep -n 'Text and file' "$sb/pipe.md")"
uvpy "$tables" "$sb/pipe.md" >/dev/null || fail "a table with an escaped pipe should check clean"
uvpy "$validator" "$sb/pipe.md" --catalog "$repo_root/workflows" >/dev/null || fail "a finding with a pipe should validate"

# Generated tables: current examples pass; a drifted cell fails the check; --write repairs it.
uvpy "$tables" "$ta_src" "$pp_src" >"$tmpdir/tables.out" 2>&1 || fail "catalog examples' tables should match their blocks:
$(cat "$tmpdir/tables.out")"
sed 's/^| Script distribution | Unknown (not in the brief) | Unknown/| Script distribution | Fine | Unknown/' "$ta_src" >"$sb/drift.md"
if uvpy "$tables" "$sb/drift.md" >"$tmpdir/tables.out" 2>&1; then fail "a drifted table should fail assessment-tables.py"; fi
grep -q "FAIL" "$tmpdir/tables.out" || fail "a drifted table should report FAIL"
uvpy "$tables" --write "$sb/drift.md" >/dev/null && cmp -s "$sb/drift.md" "$ta_src" \
  || fail "assessment-tables.py --write should restore the generated table"

# Keys: a short name in a block stands for a document id; ddx.links keep full ids and pins, and the
# document records what each key resolved to, so repointing a key is never a silent change.
printf 'keys:\n  nodejs: component-profile-nodejs-reusable\n  python: component-profile-python-reusable\n' >"$sb/keys.yml"
sed -e 's/^    - {id: component-profile-nodejs-reusable, label: Node.js}/    - {id: nodejs, label: Node.js}/' \
    -e 's/^    - {id: component-profile-python-reusable, label: Python}/    - {id: python, label: Python}/' \
    -e 's/subject: component-profile-nodejs-reusable,/subject: nodejs,/' \
    -e 's/subject: component-profile-python-reusable,/subject: python,/' \
    -e 's/^assessment:/keys:\n  nodejs: component-profile-nodejs-reusable\n  python: component-profile-python-reusable\nassessment:/' "$ta_src" >"$sb/keyed.md"
grep -q 'id: nodejs, label' "$sb/keyed.md" && grep -q 'subject: python,' "$sb/keyed.md" || fail "test setup: keys were not substituted"
uvpy "$validator" "$sb/keyed.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 || fail "a keyed assessment should validate:
$(cat "$tmpdir/case.out")"
uvpy "$tables" "$sb/keyed.md" >/dev/null || fail "a keyed assessment should generate the same tables as the full-id one"
sed -e 's/^    - {id: nodejs, label: Node.js}/    - {id: nodejs-unknown, label: Node.js}/' "$sb/keyed.md" >"$sb/case.md"
uvpy "$validator" "$sb/case.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 && fail "an unknown key is taken as an id and must be linked"
grep -Eq "BLOCKING +assessment\.subjects .*'nodejs-unknown' is not linked" "$tmpdir/case.out" || fail "an unknown key should read as an unlinked id:
$(cat "$tmpdir/case.out")"
expect_block "$sb/keyed.md" 's/^    - {id: component-profile-python-reusable, kind: evaluates, rev: example}/    - {id: python, kind: evaluates, rev: example}\n    - {id: component-profile-python-reusable, kind: supported_by, rev: example}/' "BLOCKING +keys .*both a key in keys.yml and a linked document id"
# Repointing a key is caught in every document that used it; a document must record what it used.
printf 'keys:\n  nodejs: component-profile-python-reusable\n  python: component-profile-nodejs-reusable\n' >"$sb/keys.yml"
expect_block "$sb/keyed.md" 's/^$/&/' "BLOCKING +keys .*key 'nodejs' resolves to 'component-profile-python-reusable' in keys.yml, but this document records 'component-profile-nodejs-reusable'"
printf 'keys:\n  nodejs: component-profile-nodejs-reusable\n  python: component-profile-python-reusable\n' >"$sb/keys.yml"
expect_block "$sb/keyed.md" '/^  python: component-profile-python-reusable$/d' "BLOCKING +keys .*key 'python' resolves to .* records None"
expect_block "$sb/keyed.md" 's/^  python: component-profile-python-reusable$/  python: component-profile-python-reusable\n  old: component-profile-go-reusable/' "BLOCKING +keys .*records key 'old', which keys.yml no longer defines"
# keys.yml itself: a repeated key, a key that is a document id, a boolean-looking key, a bad shape.
printf 'keys:\n  nodejs: component-profile-nodejs-reusable\n  nodejs: component-profile-python-reusable\n' >"$sb/keys.yml"
expect_block "$sb/keyed.md" 's/^$/&/' "BLOCKING +keys .*duplicate key 'nodejs'"
printf -- '---\nddx:\n  id: some-doc-id\n---\nstub\n' >"$sb/stub.md"
printf 'keys:\n  some-doc-id: component-profile-nodejs-reusable\n' >"$sb/keys.yml"
expect_block "$sb/keyed.md" 's/^$/&/' "BLOCKING +keys .*key 'some-doc-id' is also a document id"
rm "$sb/stub.md"
printf 'keys:\n  no: component-profile-nodejs-reusable\n' >"$sb/keys.yml"
expect_block "$sb/keyed.md" 's/^$/&/' "BLOCKING +keys .*bare yes, no, on or off as a boolean"
printf 'keys: [a]\n' >"$sb/keys.yml"
expect_block "$sb/keyed.md" 's/^$/&/' "BLOCKING +keys .*needs a .keys:. mapping"
# ...but a malformed keys.yml does not block a document that has no block.
cp "$repo_root/workflows/activities/01-frame/artifacts/prd/example.md" "$sb/prd.md"
uvpy "$validator" "$sb/prd.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 || fail "a bad keys.yml should not block a document without a block:
$(cat "$tmpdir/case.out")"
# A position paper uses keys the same way, for its subject and its based_on assessment.
printf 'keys:\n  python: component-profile-python-reusable\n  ta1: TA-001\n' >"$sb/keys.yml"
sed -e 's/subject: component-profile-python-reusable/subject: python/' \
    -e 's/based_on: \[{assessment: TA-001,/based_on: [{assessment: ta1,/' \
    -e 's/^recommendations:/keys:\n  python: component-profile-python-reusable\n  ta1: TA-001\nrecommendations:/' "$pp_src" >"$sb/ppkeyed.md"
grep -q 'assessment: ta1' "$sb/ppkeyed.md" || fail "test setup: paper keys were not substituted"
uvpy "$validator" "$sb/ppkeyed.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 || fail "a keyed position paper should validate:
$(cat "$tmpdir/case.out")"
uvpy "$tables" "$sb/ppkeyed.md" >/dev/null || fail "a keyed position paper should generate the same table"
rm -f "$sb/keys.yml" "$sb/ppkeyed.md" "$sb/keyed.md"

# Figure attributes: {basis=... accessed=... source=...} is checked wherever it appears; code is not.
fig() {  # text placed after the Findings heading (\n = newline), expected regex (empty = must pass)
  sed "s|^## Findings\$|## Findings\n\n$1|" "$ta_src" >"$sb/fig.md"
  if [ -z "$2" ]; then
    uvpy "$validator" "$sb/fig.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 || fail "figure /$1/ should pass:
$(cat "$tmpdir/case.out")"
  else
    if uvpy "$validator" "$sb/fig.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1; then fail "figure /$1/ should block"; fi
    grep -Eq "$2" "$tmpdir/case.out" || fail "figure /$1/ should report /$2/:
$(cat "$tmpdir/case.out")"
  fi
}
fig 'Five years. {basis=published accessed=2026-11-06 source="postgresql.org/support"}' ""
fig 'Not stated. {basis=not-published}' ""
fig 'Cost per token. {basis=derived inputs="GPU price; tokens per day" method="analysis/cost_model.py"}' ""
fig 'Break-even. {basis=derived inputs="GPU price"}' "BLOCKING +figure\.method "
fig 'Break-even. {basis=derived}' "BLOCKING +figure\.inputs "
fig 'Total. {inputs="a; b" method="a + b"}' "BLOCKING +figure\.basis "
fig 'Syntax is `{basis=wrong}` in code and {keys=pg role=evaluates} elsewhere.' ""
fig 'Double ``{basis=wrong}`` backticks, and a path {basis=published accessed=2026-11-06 source="api/{id}/x"}.' ""
fig 'A brace in a value. {basis=published accessed=2026-11-06 source="}price"}' ""
fig 'Spaced. {Basis = published  ACCESSED = 2026-11-06 source = x}' ""
fig 'Wrapped. {basis=published\n  accessed=2026-11-06\n  source=x}' ""
fig 'Docs:\n\n~~~\n{basis=wrong}\n~~~' ""
fig 'Docs:\n\n````markdown\n```\n{basis=wrong}\n```\n````' ""
fig '<!-- {basis=wrong} -->' ""
fig 'See [the page](https://x.example/a "{basis=wrong}").' ""
fig 'Five years. {basis=guess accessed=2026-11-06 source=x}' "BLOCKING +figure\.basis "
fig 'Five years. {BASIS=guess accessed=2026-11-06 source=x}' "BLOCKING +figure\.basis "
fig 'Five years. {basis=published, accessed=2026-11-06 source=x}' "BLOCKING +figure\.basis .*without punctuation"
fig 'Five years. {basis=third-party accessed=2026-11-06}' "BLOCKING +figure\.source "
fig 'Five years. {basis=published source=x}' "BLOCKING +figure\.accessed "
fig 'Five years. {basis=published accessed=2026-13-45 source=x}' "BLOCKING +figure\.accessed .*not a YYYY-MM-DD"
fig 'Five years. {accessed=2026-11-06}' "BLOCKING +figure\.basis "
fig 'Wrapped. {basis=guess\n  accessed=2026-11-06 source=x}' "BLOCKING +figure\.basis "
fig 'Twice. {basis=guess basis=published accessed=2026-11-06 source=x}' "BLOCKING +figure\.duplicate .*basis"
fig 'Quoted brace. {basis=guess source="api/{id}" accessed=2026-11-06}' "BLOCKING +figure\.basis "
# The finding points at the line the attribute list is on.
fig 'Five years. {basis=guess accessed=2026-11-06 source=x}' "BLOCKING +figure\.basis "
want="$(grep -n 'basis=guess' "$sb/fig.md" | head -1 | cut -d: -f1)"
grep -Eq "figure\.basis .*\[line $want\]" "$tmpdir/case.out" || fail "figure finding should be on line $want:
$(cat "$tmpdir/case.out")"
# Under a profile that validates structure only by default, a figure finding is a warning until
# --tier publish, when it blocks.
proj="$tmpdir/atlasproj"; mkdir -p "$proj/knowledge"
printf 'flows:\n  - id: atlas\n    profile: technology-atlas\n    root: knowledge/\n' >"$proj/.helix.yml"
cp "$repo_root/workflows/activities/00-discover/artifacts/criteria.yml" "$proj/knowledge/"
sed -e 's|^## Findings$|## Findings\n\nFive years. {basis=guess accessed=2026-11-06 source=x}|' "$ta_src" >"$proj/knowledge/TA-001.md"
uvpy "$validator" "$proj/knowledge/TA-001.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 \
  && grep -Eq "^WARNING +figure\.basis " "$tmpdir/case.out" || fail "a figure finding should be a warning at the default tier:
$(cat "$tmpdir/case.out")"
if uvpy "$validator" "$proj/knowledge/TA-001.md" --catalog "$repo_root/workflows" --tier publish >"$tmpdir/case.out" 2>&1; then
  fail "a figure finding should block at the publish tier"
fi
grep -Eq "^BLOCKING +figure\.basis " "$tmpdir/case.out" || fail "expected a blocking figure.basis at the publish tier:
$(cat "$tmpdir/case.out")"

# Reader views: a reusable brief closes with a Views section of four headings. A brief with none
# predates the section and only warns, at either tier, so it still publishes; a Views section that
# drops or empties a heading blocks.
brief_src="$repo_root/workflows/activities/00-discover/artifacts/component-profile/example-reusable.md"
awk '/^## Views$/{skip=1} /^## Confidence$/{skip=0} !skip' "$brief_src" >"$sb/noviews.md"
grep -q '^## Views$' "$sb/noviews.md" && fail "test setup: the Views section was not removed"
for tier in default publish; do
  uvpy "$validator" "$sb/noviews.md" --catalog "$repo_root/workflows" --tier "$tier" >"$tmpdir/case.out" 2>&1 \
    && grep -Eq "^WARNING +views .*no Views section" "$tmpdir/case.out" || fail "a brief with no Views section should warn and pass at the $tier tier:
$(cat "$tmpdir/case.out")"
done
expect_block "$brief_src" 's/^### Finance$/### Money/' "BLOCKING +views .*no .### Finance. heading"
awk '/^### Apps Dev$/{print; skip=1; next} /^## Confidence$/{skip=0} !skip' "$brief_src" >"$sb/emptyview.md"
expect_block "$sb/emptyview.md" 's/^$/&/' "BLOCKING +views .*### Apps Dev. is empty"
sed 's/^### Finance$/### Money/' "$brief_src" >"$proj/knowledge/brief.md"
uvpy "$validator" "$proj/knowledge/brief.md" --catalog "$repo_root/workflows" >"$tmpdir/case.out" 2>&1 \
  && grep -Eq "^WARNING +views .*Finance" "$tmpdir/case.out" || fail "a malformed Views section should be a warning at an atlas flow's default tier:
$(cat "$tmpdir/case.out")"

# A Decision Brief's identifier is read from ddx.id, not the text.
db_src="$repo_root/workflows/activities/02-design/artifacts/decision-brief/example.md"
db_case() {  # file, expected exit, finding regex (empty: none expected), message
  local rc=0
  uvpy "$validator" "$1" --type decision-brief --tier publish --catalog "${db_catalog:-$repo_root/workflows}" >"$tmpdir/case.out" 2>&1 || rc=$?
  [ "$rc" = "$2" ] && { [ -z "$3" ] || grep -Eq "$3" "$tmpdir/case.out"; } || fail "$4 (exit $rc):
$(cat "$tmpdir/case.out")"
}
awk 'f >= 2; /^---$/ {f++}' "$db_src" | grep -q "DB-[0-9]" && fail "the decision-brief example text should not cite its id"
perl -pe 's/^      kind: (informed_by|evaluates)\n/$&      rev: git:0123456789abcdef\n/' "$db_src" >"$tmpdir/db.md"
db_case "$tmpdir/db.md" 0 "" "a pinned decision brief with a DB-nnn ddx.id should pass the publish tier"
sed 's/^  id: DB-001$/  id: DB-001-extra/' "$tmpdir/db.md" >"$tmpdir/db-bad-id.md"
db_case "$tmpdir/db-bad-id.md" 1 "^BLOCKING +pattern_checks.0 .*ddx.id must be a valid Decision Brief identifier" \
  "a decision brief whose ddx.id is not exactly DB-nnn should block on pattern_checks.0"
perl -0pe 's/^  id: DB-001\n/  id: |\n    DB-001\n/m' "$tmpdir/db.md" >"$tmpdir/db-newline-id.md"
db_case "$tmpdir/db-newline-id.md" 1 "^BLOCKING +pattern_checks.0 " \
  "a ddx.id with a trailing newline is not exactly DB-nnn (full match, not \$)"
awk 'f >= 2; /^---$/ {f++}' "$db_src" >"$tmpdir/db-no-fm.md"
for chomp in '|' '|-'; do  # the id as the last key: the front matter's last line break is YAML's
  { printf -- '---\nddx:\n  type: decision-brief\n  authoring:\n    home: repo\n  id: %s\n    DB-001\n---\n' "$chomp"; cat "$tmpdir/db-no-fm.md"; } >"$tmpdir/db-last-id.md"
  if [ "$chomp" = '|' ]; then
    db_case "$tmpdir/db-last-id.md" 1 "^BLOCKING +pattern_checks.0 " "a last-key ddx.id with a trailing newline is not exactly DB-nnn"
  else
    db_case "$tmpdir/db-last-id.md" 0 "" "a last-key ddx.id written with |- is exactly DB-nnn"
  fi
done
db_case "$tmpdir/db-no-fm.md" 0 "" "a decision brief without a ddx block is valid prose; the ddx.id check is skipped"
{ printf -- '---\ntitle: A brief\n---\n'; cat "$tmpdir/db-no-fm.md"; } >"$tmpdir/db-other-fm.md"
db_case "$tmpdir/db-other-fm.md" 0 "" "unrelated front matter does not make the ddx.id check apply"
{ printf -- '---\nddx:\n  type: decision-brief\n  authoring:\n    home: repo\n---\n\nDB-001\n'; cat "$tmpdir/db-no-fm.md"; } >"$tmpdir/db-no-id.md"
db_case "$tmpdir/db-no-id.md" 1 "^BLOCKING +pattern_checks.0 " "an id in the body does not stand in for a missing ddx.id"
mkdir -p "$tmpdir/dbcat/activities/02-design/artifacts"
cp -R "$repo_root/workflows/activities/02-design/artifacts/decision-brief" "$tmpdir/dbcat/activities/02-design/artifacts/"
sed -i.bak 's/^      in: ddx.id$/      in: frontmatter.id/' "$tmpdir/dbcat/activities/02-design/artifacts/decision-brief/meta.yml"
db_catalog="$tmpdir/dbcat" db_case "$tmpdir/db.md" 1 "^BLOCKING +catalog.pattern_checks.0 .*unknown pattern_checks .in: frontmatter.id." \
  "an unknown pattern_checks in: is a catalog error, not a pass"
sed -i.bak 's/^      in: frontmatter.id$/      in: ddx.authoring.home/' "$tmpdir/dbcat/activities/02-design/artifacts/decision-brief/meta.yml"
db_catalog="$tmpdir/dbcat" db_case "$tmpdir/db.md" 1 "^BLOCKING +catalog.pattern_checks.0 .*top-level" \
  "a nested in: ddx.a.b is a catalog error, not an empty value"
sed -i.bak 's/^      in: ddx.authoring.home$/      in: body/' "$tmpdir/dbcat/activities/02-design/artifacts/decision-brief/meta.yml"
db_catalog="$tmpdir/dbcat" db_case "$tmpdir/db.md" 1 "^BLOCKING +catalog.pattern_checks.0 .*id_format" \
  "pattern: id_format against the body is a catalog error"
# A pattern check reads fields as written: absent or null links are empty, not the text `[]`.
perl -0pi -e 's/    - pattern: id_format\n      in: body\n/    - pattern: ".+"\n      in: ddx.links\n/' "$tmpdir/dbcat/activities/02-design/artifacts/decision-brief/meta.yml"
grep -q 'in: ddx.links' "$tmpdir/dbcat/activities/02-design/artifacts/decision-brief/meta.yml" || fail "the links pattern fixture did not apply"
for links in '' '  links:\n'; do
  { printf -- "---\nddx:\n  id: DB-001\n  type: decision-brief\n  authoring:\n    home: repo\n$links---\n"; cat "$tmpdir/db-no-fm.md"; } >"$tmpdir/db-no-links.md"
  db_catalog="$tmpdir/dbcat" db_case "$tmpdir/db-no-links.md" 1 "^BLOCKING +pattern_checks.0 " \
    "a pattern check requiring links should block when links are ${links:+null}${links:-absent}"
done
# A decision brief is read by the person deciding: the human-facing avoid list applies to the units the prose
# audit reads. Hidden regions, skipped lines, quoted mentions and a dash meaning "none" are not reported.
uvpy - "$db_src" "$tmpdir/db-slop.md" <<'PYEOF'
import sys
text = open(sys.argv[1], encoding="utf-8").read().replace("## Context\n", "## Context\n\nThis brief weighs ADR-009 — a choice that boasts a gate and serves as one. Not a guess, but a record.\n", 1)
open(sys.argv[2], "w", encoding="utf-8").write(text + """
- **Option**: a bold label.
- **Choice:** a bold label with the colon inside.
- **Skipped**: a machine-read line.
<!--
- **Private**: note
-->
<!-- auto: start -->
- **Generated**: row
<!-- /auto -->

| Item | Note |
|------|------|
| Cache | — |
| Store | Per SPIKE-002 |
| Quoted | "ADR-010" |

Visible text. <!--
- **Hidden:** note
-->
- **Aftercomment**: a visible label after the comment closes.

~~~
- **Tilde:** fenced
```
~~~
- **Afterfence**: a visible label after the fence closes.

See `<!--` in the text here.

- **Aftercode**: a visible label after an inline-code comment opener.
""")
PYEOF
mkdir -p "$tmpdir/stylecat/activities/02-design/artifacts"
cp -R "$repo_root/workflows/activities/02-design/artifacts/decision-brief" "$tmpdir/stylecat/activities/02-design/artifacts/"
cp "$repo_root/workflows/voice.yml" "$tmpdir/stylecat/"
perl -0pi -e 's/^  audience: human\n/$&  skip_lines: ["^- \\\\*\\\\*Skipped"]\n/m' "$tmpdir/stylecat/activities/02-design/artifacts/decision-brief/meta.yml"
style_case() {  # extra flags; prints findings to case.out, returns the exit status
  local rc=0
  uvpy "$validator" "$tmpdir/db-slop.md" --catalog "$tmpdir/stylecat" --type decision-brief "$@" >"$tmpdir/case.out" 2>&1 || rc=$?
  return $rc
}
style_case || fail "style findings are warnings by default:
$(cat "$tmpdir/case.out")"
for rule in "record identifier 'ADR-009'" "record identifier 'SPIKE-002'" "narration 'This brief'" "em dash" \
            "copula avoidance 'boasts'" "contrastive reversal" "bold-label bullet '\*\*Option\*\*:'" "bold-label bullet '\*\*Choice:\*\*'"; do
  grep -Eq "^WARNING +prose.style +$rule" "$tmpdir/case.out" || fail "the decision-brief prose audit should report $rule:
$(cat "$tmpdir/case.out")"
done
grep -Eq "^WARNING +prose.avoid .*serves as" "$tmpdir/case.out" || fail "serves as is a voice-profile phrase:
$(cat "$tmpdir/case.out")"
for seen in Aftercomment Afterfence Aftercode; do
  grep -Eq "^WARNING +prose.style +bold-label bullet .\*\*$seen" "$tmpdir/case.out" || fail "a visible label after a hidden region should be read ($seen):
$(cat "$tmpdir/case.out")"
done
for quiet in "Private" "Generated" "Skipped" "Hidden" "Tilde" "ADR-010" "'serves as'"; do
  grep -E "prose.style" "$tmpdir/case.out" | grep -Fq "$quiet" && fail "prose.style should not report $quiet:
$(cat "$tmpdir/case.out")"
done
[ "$(grep -Ec "prose.style +em dash" "$tmpdir/case.out")" = 1 ] || fail "a cell holding only a dash means none, not an em dash:
$(cat "$tmpdir/case.out")"
rc=0; style_case --strict-prose || rc=$?
[ "$rc" = 1 ] && grep -Eq "^BLOCKING +prose.style " "$tmpdir/case.out" || fail "--strict-prose should make the style findings blocking (exit $rc):
$(cat "$tmpdir/case.out")"
# In a flow whose default tier is structure-only, --strict-prose warns at the default tier and blocks at publish.
cp "$tmpdir/db-slop.md" "$proj/knowledge/DB-001.md"
rc=0; uvpy "$validator" "$proj/knowledge/DB-001.md" --type decision-brief --catalog "$repo_root/workflows" --strict-prose >"$tmpdir/case.out" 2>&1 || rc=$?
[ "$rc" = 0 ] && grep -Eq "^WARNING +prose.style " "$tmpdir/case.out" && ! grep -Eq "^BLOCKING +prose.style " "$tmpdir/case.out" \
  || fail "strict prose should warn at an atlas flow's default tier (exit $rc):
$(cat "$tmpdir/case.out")"
rc=0; uvpy "$validator" "$proj/knowledge/DB-001.md" --type decision-brief --catalog "$repo_root/workflows" --strict-prose --tier publish >"$tmpdir/case.out" 2>&1 || rc=$?
[ "$rc" = 1 ] && grep -Eq "^BLOCKING +prose.style " "$tmpdir/case.out" || fail "strict prose should block at the publish tier (exit $rc):
$(cat "$tmpdir/case.out")"
rm "$proj/knowledge/DB-001.md"

# The guard docsync runs on a shared draft's edits. docsync hands it a copy outside the project.
guard="$repo_root/skills/helix/scripts/assessment-tables-guard"
[ -x "$guard" ] || fail "the table guard should be executable"
mkdir -p "$sb/copy"
expect_guard() {  # expected status, copy, label; HELIX_GUARD_DOC is the caller's
  local status=0
  "$guard" "$2" >"$tmpdir/guard.out" 2>&1 || status=$?
  [ "$status" = "$1" ] || fail "table guard ($3) should exit $1, not $status:
$(cat "$tmpdir/guard.out")"
}
cp "$sb/TA-001.md" "$sb/copy/TA-001.md"
HELIX_GUARD_DOC="$sb/TA-001.md" expect_guard 0 "$sb/copy/TA-001.md" "unchanged tables"
sed 's/^| Script distribution |\(.*\)| none |$/| Script distribution | Changed in the draft | none |/' \
  "$sb/TA-001.md" >"$sb/copy/TA-001.md"
! cmp -s "$sb/TA-001.md" "$sb/copy/TA-001.md" || fail "the table guard fixture should change a generated table"
HELIX_GUARD_DOC="$sb/TA-001.md" expect_guard 1 "$sb/copy/TA-001.md" "changed table"
HELIX_GUARD_DOC="" expect_guard 2 "$sb/copy/TA-001.md" "no document named"
HELIX_GUARD_DOC="$sb/case.md" expect_guard 2 "$sb/copy/TA-001.md" "another document named"
[ -z "$(find "$sb" -name '.helix-guard.*')" ] || fail "the table guard should remove its probe"

echo "OK: validate-instance.py passes all $count catalog examples and $ux optional-section fixtures, holds the deliverable to its voice profile, rejects the broken PRD fixture, checks visual blocks and structured assessment, recommendation and weight blocks, keys, figure attributes, and reader views, and errors on unresolvable types"
