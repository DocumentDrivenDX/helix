#!/usr/bin/env bash
# Validate that the generated/published site content is current and complete.
#
# The site's reference content is a projection of upstream sources. `documentor site` assembles
# it from the `.helix.yml` publish block:
#   the guide                          : docs/guide/      -> content/guide
#   the record (site.record)           : docs/helix/      -> content/artifacts
#   section reference (generate-reference.py): workflows/, SKILL.md, the gate scripts -> content/{artifact-types,concerns,reference/workflow-modes,reference/anti-slop-rules}
#   section research (publish-resources.py)  : docs/resources/ -> content/research
#
# This gate re-runs the generators in an isolated clone (`documentor site --check`) and fails when
# committed output drifts from what the sources produce. It also fails when the working tree under
# the generated paths has uncommitted modifications or untracked files (including pages that were
# regenerated but never committed).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

content="docs/website/content"
generated_dirs=("$content/artifact-types" "$content/concerns" "$content/artifacts" "$content/guide" "$content/research" "$content/reference/workflow-modes" "$content/reference/anti-slop-rules" "$content/schemas")

echo "Checking working tree for uncommitted generated content..."
if porcelain="$(git status --porcelain -- "${generated_dirs[@]}")" && [[ -n "$porcelain" ]]; then
  echo "FAIL: generated site content has uncommitted changes (modified or untracked files)." >&2
  echo "Regenerate, then commit the result:" >&2
  echo "  uv run --project tools/documentor documentor site --root . --no-build" >&2
  echo "$porcelain" >&2
  exit 1
fi

echo "Regenerating site reference content in an isolated clone (no working-tree writes)..."
if ! uv run --project tools/documentor documentor site --root . --no-build --check >/dev/null; then
  echo "FAIL: generated site content is out of date with its sources." >&2
  echo "Run the generators and commit the result:" >&2
  echo "  uv run --project tools/documentor documentor site --root . --no-build" >&2
  exit 1
fi

# Coverage signal: upstream sources have a matching rendered page in each generated section.
src_concerns=$(find workflows/concerns -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')
# Family READMEs (e.g. README-auth-family.md) are published alongside concerns
# but are not concerns themselves; exclude them from the coverage count.
out_concerns=$(find "$content/concerns" -name '*.md' ! -name '_index.md' ! -name 'README-*.md' | wc -l | tr -d ' ')
src_arttypes=$(find workflows/activities/*/artifacts -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')
out_arttypes=$(find "$content/artifact-types" -name '*.md' ! -name '_index.md' | wc -l | tr -d ' ')
src_modes=$(find workflows/modes -maxdepth 1 -name '*.md' ! -name '_*.md' | wc -l | tr -d ' ')
out_modes=$(find "$content/reference/workflow-modes" -name '*.md' ! -name '_index.md' | wc -l | tr -d ' ')
src_research=$(find docs/resources -maxdepth 1 -name '*.md' | wc -l | tr -d ' ')
out_research=$(find "$content/research" -name '*.md' ! -name '_index.md' | wc -l | tr -d ' ')
src_guide=$(find docs/guide/developer -name '*.md' | wc -l | tr -d ' ')
out_guide=$(find "$content/guide/developer" -name '*.md' ! -name '_index.md' | wc -l | tr -d ' ')
src_record=$(find docs/helix -name '*.md' | wc -l | tr -d ' ')
out_record=$(find "$content/artifacts" -name '*.md' ! -name '_index.md' | wc -l | tr -d ' ')
out_schemas=$(find "$content/schemas" -type f | wc -l | tr -d ' ')

[[ "$src_concerns" == "$out_concerns" ]] || {
  echo "FAIL: $src_concerns concern sources but $out_concerns rendered concern pages" >&2; exit 1; }
[[ "$src_arttypes" == "$out_arttypes" ]] || {
  echo "FAIL: $src_arttypes artifact-type sources but $out_arttypes rendered pages" >&2; exit 1; }
[[ "$src_modes" == "$out_modes" ]] || {
  echo "FAIL: $src_modes workflow-mode sources but $out_modes rendered mode pages" >&2; exit 1; }
[[ "$src_research" == "$out_research" ]] || {
  echo "FAIL: $src_research research sources but $out_research rendered research pages" >&2; exit 1; }
[[ "$src_guide" == "$out_guide" ]] || {
  echo "FAIL: $src_guide developer guide sources but $out_guide rendered guide pages" >&2; exit 1; }
[[ "$src_record" == "$out_record" ]] || {
  echo "FAIL: $src_record record sources but $out_record rendered artifact record pages" >&2; exit 1; }
[[ "$out_schemas" -ge 1 ]] || {
  echo "FAIL: expected schema publish output under $content/schemas" >&2; exit 1; }

echo "OK: generated content current and complete ($out_concerns concerns, $out_arttypes artifact types, $out_modes modes, $out_research research, $out_guide guide, $out_record record, $out_schemas schema files)"