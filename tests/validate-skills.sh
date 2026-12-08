#!/usr/bin/env bash
set -euo pipefail

. "$(dirname "${BASH_SOURCE[0]}")/../scripts/lib/uvpy.sh"

repo_root="${HELIX_VALIDATE_SKILLS_REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
skills_dir="$repo_root/skills"
agents_package_dir="$repo_root/.agents/skills"
claude_package_dir="$repo_root/.claude/skills"

# Skills whose SKILL.md must carry an argument-hint. A function rather than
# an associative array so the script runs under macOS's default bash 3.2.
requires_argument_hint() {
  case "$1" in
    helix) return 0 ;;
    *) return 1 ;;
  esac
}

fail() {
  printf 'skill validation failed: %s\n' "$*" >&2
  exit 1
}

assert_file_contains() {
  local path="$1"
  local needle="$2"
  local message="$3"

  [[ -f "$path" ]] || fail "missing file for validation: $path"
  if ! grep -Fq "$needle" "$path"; then
    fail "$message"
  fi
}

assert_file_not_contains() {
  local path="$1"
  local needle="$2"
  local message="$3"

  [[ -f "$path" ]] || fail "missing file for validation: $path"
  if grep -Fq "$needle" "$path"; then
    fail "$message"
  fi
}

assert_command_fails() {
  local output_file="$1"
  local message="$2"
  shift 2

  if "$@" >"$output_file" 2>&1; then
    fail "$message"
  fi
}

assert_output_contains() {
  local haystack="$1"
  local needle="$2"
  local message="$3"

  if [[ "$haystack" != *"$needle"* ]]; then
    printf 'expected substring: %s\nin:\n%s\n' "$needle" "$haystack" >&2
    fail "$message"
  fi
}

# ---------- Plugin layout checks ----------

uvpy "$repo_root/scripts/helix_validate_artifact_meta.py"

plugin_manifest="$repo_root/.claude-plugin/plugin.json"
[[ -f "$plugin_manifest" ]] || fail "missing plugin manifest at .claude-plugin/plugin.json"
codex_plugin_manifest="$repo_root/.codex-plugin/plugin.json"
[[ -f "$codex_plugin_manifest" ]] || fail "missing Codex plugin manifest at .codex-plugin/plugin.json"
agy_plugin_manifest="$repo_root/.antigravity-plugin/plugin.json"
[[ -f "$agy_plugin_manifest" ]] || fail "missing Antigravity plugin manifest at .antigravity-plugin/plugin.json"
plugin_hooks="$repo_root/hooks/hooks.json"
marketplace_manifest="$repo_root/.claude-plugin/marketplace.json"

# Validate plugin.json is parseable JSON with required fields
  uvpy - "$plugin_manifest" "$codex_plugin_manifest" "$agy_plugin_manifest" "$plugin_hooks" "$marketplace_manifest" <<'PYEOF'
import json, sys
path, codex_path, agy_path, plugin_hooks, marketplace_path = sys.argv[1:6]
try:
    manifest = json.load(open(path))
except json.JSONDecodeError as e:
    print(f"invalid JSON in {path}: {e}", file=sys.stderr)
    sys.exit(1)
required = ("name", "version", "description", "skills")
missing = [k for k in required if not manifest.get(k)]
if missing:
    print(f"plugin.json missing required fields: {', '.join(missing)}", file=sys.stderr)
    sys.exit(1)
if manifest["skills"] != "./skills/":
    print(f"plugin.json skills must be ./skills/ (got {manifest['skills']!r})", file=sys.stderr)
    sys.exit(1)
# Claude Code v2.1.x auto-loads hooks/hooks.json from the standard location.
# Declaring manifest.hooks pointing at that same path causes a duplicate-load
# error and the plugin refuses to install. Reject the field here to prevent
# regression: any future hooks declaration must use a non-standard path.
if "hooks" in manifest and manifest["hooks"] == "./hooks/hooks.json":
    print("plugin.json: manifest.hooks must not duplicate the auto-loaded "
          "./hooks/hooks.json — remove the field or point at an additional path",
          file=sys.stderr)
    sys.exit(1)

try:
    codex_manifest = json.load(open(codex_path))
except json.JSONDecodeError as e:
    print(f"invalid JSON in {codex_path}: {e}", file=sys.stderr)
    sys.exit(1)
allowed_codex_fields = {
    "id",
    "name",
    "version",
    "description",
    "skills",
    "apps",
    "mcpServers",
    "interface",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
}
unknown = sorted(set(codex_manifest) - allowed_codex_fields)
if unknown:
    print(f"Codex plugin.json unsupported fields: {', '.join(unknown)}", file=sys.stderr)
    sys.exit(1)
required_codex = ("name", "version", "description", "skills", "author", "interface")
missing = [k for k in required_codex if not codex_manifest.get(k)]
if missing:
    print(f"Codex plugin.json missing required fields: {', '.join(missing)}", file=sys.stderr)
    sys.exit(1)
if codex_manifest["name"] != manifest["name"]:
    print("Codex plugin.json name must match Claude plugin.json name", file=sys.stderr)
    sys.exit(1)
if codex_manifest["version"] != manifest["version"]:
    print("Codex plugin.json version must match Claude plugin.json version", file=sys.stderr)
    sys.exit(1)
# The marketplace entry version must also match. Claude Code resolves a plugin's
# version from plugin.json's `version` field, so a drifted marketplace.json (or a
# manifest left un-bumped at release) silently ships a version the updater ignores.
# Keep all three locked together at PR time; the release tag guard checks them
# against the tag at release time.
try:
    market = json.load(open(marketplace_path))
except (OSError, json.JSONDecodeError) as e:
    print(f"invalid or missing marketplace.json at {marketplace_path}: {e}", file=sys.stderr)
    sys.exit(1)
market_entries = [p for p in market.get("plugins", []) if p.get("name") == manifest["name"]]
if not market_entries:
    print(f"marketplace.json has no plugin entry named {manifest['name']!r}", file=sys.stderr)
    sys.exit(1)
market_version = market_entries[0].get("version")
if market_version != manifest["version"]:
    print(f"marketplace.json version {market_version!r} must match plugin.json version "
          f"{manifest['version']!r}", file=sys.stderr)
    sys.exit(1)
if codex_manifest["description"] != manifest["description"]:
    print("Codex plugin.json description must match Claude plugin.json description", file=sys.stderr)
    sys.exit(1)
if codex_manifest["skills"] != "./skills/":
    print(
        f"Codex plugin.json skills must be ./skills/ (got {codex_manifest['skills']!r})",
        file=sys.stderr,
    )
    sys.exit(1)
author = codex_manifest.get("author")
if not isinstance(author, dict) or not author.get("name"):
    print("Codex plugin.json author.name is required", file=sys.stderr)
    sys.exit(1)
interface = codex_manifest.get("interface")
if not isinstance(interface, dict):
    print("Codex plugin.json interface must be an object", file=sys.stderr)
    sys.exit(1)
required_interface = (
    "displayName",
    "shortDescription",
    "longDescription",
    "developerName",
    "category",
    "capabilities",
    "defaultPrompt",
)
missing_interface = [k for k in required_interface if not interface.get(k)]
if missing_interface:
    print(
        "Codex plugin.json interface missing required fields: "
        + ", ".join(missing_interface),
        file=sys.stderr,
    )
    sys.exit(1)
if not isinstance(interface["capabilities"], list) or not all(
    isinstance(value, str) and value.strip() for value in interface["capabilities"]
):
    print("Codex plugin.json interface.capabilities must be an array of strings", file=sys.stderr)
    sys.exit(1)
default_prompt = interface["defaultPrompt"]
if not isinstance(default_prompt, list) or not default_prompt:
    print("Codex plugin.json interface.defaultPrompt must be a non-empty array", file=sys.stderr)
    sys.exit(1)
if len(default_prompt) > 3 or any(
    not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 128
    for prompt in default_prompt
):
    print(
        "Codex plugin.json interface.defaultPrompt entries must be 1-3 non-empty strings at most 128 characters",
        file=sys.stderr,
    )
    sys.exit(1)

try:
    agy_manifest = json.load(open(agy_path))
except json.JSONDecodeError as e:
    print(f"invalid JSON in {agy_path}: {e}", file=sys.stderr)
    sys.exit(1)
allowed_agy_fields = {
    "$schema",
    "name",
    "displayName",
    "description",
    "version",
    "disabled",
    "logo",
    "suggestedPrompts",
    "skills",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
unknown_agy = sorted(set(agy_manifest) - allowed_agy_fields)
if unknown_agy:
    print(f"Antigravity plugin.json unsupported fields: {', '.join(unknown_agy)}", file=sys.stderr)
    sys.exit(1)
required_agy = ("name", "displayName", "version", "description", "author")
missing_agy = [k for k in required_agy if not agy_manifest.get(k)]
if missing_agy:
    print(f"Antigravity plugin.json missing required fields: {', '.join(missing_agy)}", file=sys.stderr)
    sys.exit(1)
for field in ("name", "version", "description"):
    if agy_manifest[field] != manifest[field]:
        print(f"Antigravity plugin.json {field} must match Claude plugin.json {field}", file=sys.stderr)
        sys.exit(1)
suggested = agy_manifest.get("suggestedPrompts")
if suggested is not None:
    if not isinstance(suggested, list) or not (1 <= len(suggested) <= 3) or any(
        not isinstance(p, str) or not p.strip() for p in suggested
    ):
        print("Antigravity plugin.json suggestedPrompts must be 1-3 non-empty strings", file=sys.stderr)
        sys.exit(1)
import os
logo = agy_manifest.get("logo")
if logo is not None:
    logo_path = os.path.join(os.path.dirname(os.path.dirname(agy_path)), logo)
    if not os.path.isfile(logo_path):
        print(f"Antigravity plugin.json logo file not found: {logo}", file=sys.stderr)
        sys.exit(1)
# The standard hooks file is optional; when present, validate shape.
import os
if os.path.exists(plugin_hooks):
    try:
        hooks = json.load(open(plugin_hooks))
    except json.JSONDecodeError as e:
        print(f"invalid JSON in {plugin_hooks}: {e}", file=sys.stderr)
        sys.exit(1)
    if not isinstance(hooks, dict):
        print(f"{plugin_hooks} must contain a JSON object", file=sys.stderr)
        sys.exit(1)
    if "hooks" not in hooks:
        print(f"{plugin_hooks} must define a 'hooks' key", file=sys.stderr)
        sys.exit(1)
    # 'version' is NOT part of the Claude Code plugin hooks schema (it belongs in
    # plugin.json), and Codex's strict parser rejects it ("unknown field
    # version, expected hooks"). Keep hooks.json to {"hooks": {...}} so the single
    # shared file loads in BOTH runtimes.
    if "version" in hooks:
        print(f"{plugin_hooks} must not contain a 'version' key — it is not part "
              "of the plugin hooks schema and Codex rejects it", file=sys.stderr)
        sys.exit(1)
PYEOF
  [[ $? -eq 0 ]] || fail "plugin.json validation failed"

# hooks/hooks.json is optional — Claude Code auto-loads if present.

# Verify that workflows/ references in SKILL.md files resolve from plugin root
while IFS= read -r wf_ref; do
  [[ -n "$wf_ref" ]] || continue
  wf_path="$repo_root/$wf_ref"
  [[ -f "$wf_path" ]] || fail "a SKILL.md references $wf_ref which does not exist at $wf_path"
done < <(grep -roh "workflows/[a-zA-Z0-9/_.-]*\.md" "$repo_root/skills"/*/SKILL.md 2>/dev/null | sort -u)

# ------------------------------------------

extract_frontmatter() {
  local skill_file="$1"

  awk '
    NR == 1 && $0 == "---" { in_frontmatter = 1; next }
    in_frontmatter && $0 == "---" { exit }
    in_frontmatter { print }
  ' "$skill_file"
}

extract_field() {
  local frontmatter="$1"
  local key="$2"

  printf '%s\n' "$frontmatter" | sed -n "s/^${key}:[[:space:]]*//p" | head -n1
}

[[ -d "$skills_dir" ]] || fail "missing skills directory at $skills_dir"
[[ -d "$agents_package_dir" ]] || fail "missing package directory at $agents_package_dir"
[[ -d "$claude_package_dir" ]] || fail "missing package directory at $claude_package_dir"

shopt -s nullglob
skill_dirs=("$skills_dir"/helix "$skills_dir"/helix-*)
[[ "${#skill_dirs[@]}" -gt 0 ]] || fail "no published skills found under $skills_dir"

# bash 3.2 has no mapfile; read newline-separated lines into arrays instead.
expected_skills=()
while IFS= read -r line; do expected_skills+=("$line"); done < <(
  for path in "${skill_dirs[@]}"; do
    [[ -d "$path" ]] || continue
    printf '%s\n' "${path##*/}"
  done | sort
)

# Validate .agents/skills/ symlinks — only HELIX-published skills (helix*).
# Other entries (e.g. ddx-* skills installed by the ddx runtime) are
# runtime artifacts and intentionally ignored here.
agents_published_skills=()
while IFS= read -r line; do agents_published_skills+=("$line"); done < <(
  for path in "$agents_package_dir"/helix*; do
    [[ -e "$path" || -L "$path" ]] || continue
    printf '%s\n' "${path##*/}"
  done | sort
)

# Validate .claude/skills/ symlinks — only HELIX-published skills (helix*).
claude_published_skills=()
while IFS= read -r line; do claude_published_skills+=("$line"); done < <(
  for path in "$claude_package_dir"/helix*; do
    [[ -e "$path" || -L "$path" ]] || continue
    printf '%s\n' "${path##*/}"
  done | sort
)

# Check .agents/skills/ matches skills/
expected_list="$(printf '%s\n' "${expected_skills[@]}")"
agents_published_list="$(printf '%s\n' "${agents_published_skills[@]}")"
[[ "$expected_list" == "$agents_published_list" ]] || fail "published skills in .agents/skills do not match skills/"

# Check .claude/skills/ matches skills/
claude_published_list="$(printf '%s\n' "${claude_published_skills[@]}")"
[[ "$expected_list" == "$claude_published_list" ]] || fail "published skills in .claude/skills do not match skills/"

for name in "${expected_skills[@]}"; do
  skill_file="$skills_dir/$name/SKILL.md"
  agents_package_link="$agents_package_dir/$name"
  claude_package_link="$claude_package_dir/$name"

  [[ -f "$skill_file" ]] || fail "missing SKILL.md for $name"

  # Validate .agents/skills/ symlinks
  [[ -L "$agents_package_link" ]] || fail "expected $agents_package_link to be a symlink"
  [[ "$(readlink "$agents_package_link")" == "../../skills/$name" ]] || fail "expected $agents_package_link to target ../../skills/$name"

  # Validate .claude/skills/ symlinks
  [[ -L "$claude_package_link" ]] || fail "expected $claude_package_link to be a symlink"
  [[ "$(readlink "$claude_package_link")" == "../../skills/$name" ]] || fail "expected $claude_package_link to target ../../skills/$name"

  frontmatter="$(extract_frontmatter "$skill_file")"
  [[ -n "$frontmatter" ]] || fail "missing frontmatter in $skill_file"

  skill_name="$(extract_field "$frontmatter" "name")"
  description="$(extract_field "$frontmatter" "description")"
  argument_hint="$(extract_field "$frontmatter" "argument-hint")"

  # YAML syntax check: detect unquoted colons in values that break parsers.
  # Codex's skill loader rejects these with "invalid YAML: mapping values
  # are not allowed in this context".
  while IFS= read -r line; do
    # Skip lines that are properly quoted (single or double quotes after key:)
    if [[ "$line" =~ ^[a-z-]+:\ *[\'\"] ]]; then
      continue
    fi
    # Check for a second colon-space in an unquoted value
    key_removed="${line#*: }"
    if [[ "$key_removed" == *": "* ]]; then
      fail "unquoted colon in $skill_file frontmatter: $line — wrap the value in quotes"
    fi
  done <<< "$frontmatter"

  [[ -n "$skill_name" ]] || fail "missing name field in $skill_file"
  # For symlinked skill directories, the SKILL.md name should match the
  # symlink target (not the link name), since the link is just an alias.
  if [[ -L "$skills_dir/$name" ]]; then
    target_name="$(basename "$(readlink "$skills_dir/$name")")"
    [[ "$skill_name" == "$target_name" ]] || fail "frontmatter name $skill_name does not match symlink target $target_name for alias $name"
  else
    [[ "$skill_name" == "$name" ]] || fail "frontmatter name $skill_name does not match directory $name"
  fi
  [[ -n "$description" ]] || fail "missing description field in $skill_file"

  if requires_argument_hint "$name" && [[ -z "$argument_hint" ]]; then
    fail "missing argument-hint field in $skill_file"
  fi
done

assert_file_contains \
  "$repo_root/skills/helix/SKILL.md" \
  "Use this as the HELIX entrypoint." \
  "helix skill must be the single public HELIX entrypoint"
assert_file_contains \
  "$repo_root/skills/helix/SKILL.md" \
  'Rule: do not add separate public `helix-*` skills' \
  "helix skill must prohibit reintroducing public helix-* skill sprawl"
assert_file_contains \
  "$repo_root/workflows/modes/polish.md" \
  "Require execution-ready work items to name exact files, commands, checks, fields," \
  "helix polish mode must require explicit measurable acceptance text for execution-ready work items"
assert_file_contains \
  "$repo_root/workflows/modes/polish.md" \
  "not execution-ready and route it back through planning" \
  "helix polish mode must define a flagging path for non-measurable acceptance text"
assert_file_contains \
  "$repo_root/workflows/modes/align.md" \
  "Omit a migration ledger unless the user requests one" \
  "helix align mode must not impose a migration ledger on ordinary edits"
assert_file_contains \
  "$repo_root/workflows/modes/align.md" \
  "state its source, destination, and the proposed" \
  "helix align mode must keep content moves concrete"
assert_file_not_contains \
  "$repo_root/skills/helix/SKILL.md" \
  "compatibility" \
  "helix skill must not describe helix-* compatibility layers"
[[ -f "$repo_root/workflows/modes/refresh.md" ]] || fail "helix skill must ship a refresh mode contract"
assert_file_contains \
  "$repo_root/skills/helix/SKILL.md" \
  "## Project Root Resolution" \
  "helix skill must have Project Root Resolution top-level section"
assert_file_contains \
  "$repo_root/workflows/modes/validate.md" \
  "using the Align taxonomy: \`ALIGNED\`, \`INCOMPLETE\`, \`DIVERGENT\`," \
  "helix validate mode must list the unified taxonomy"
assert_file_contains \
  "$repo_root/workflows/modes/validate.md" \
  "\`UNDERSPECIFIED\`, \`STALE_PLAN\`, or \`BLOCKED\`" \
  "helix validate mode must list the unified taxonomy"
assert_file_contains \
  "$repo_root/skills/helix/SKILL.md" \
  "Bring every artifact instance up to date with the current templates and prompts | refresh" \
  "helix skill must have routing row for refresh"
assert_file_contains \
  "$repo_root/workflows/modes/grill.md" \
  "one question at a time" \
  "helix grill mode must require one question at a time"
assert_file_contains \
  "$repo_root/workflows/modes/grill.md" \
  "recommended answer" \
  "helix grill mode must require a recommended answer per question"
assert_file_contains \
  "$repo_root/skills/helix/SKILL.md" \
  "stress-test a plan or design until shared understanding" \
  "helix skill must route grill intents to mode grill"
assert_file_contains \
  "$repo_root/workflows/modes/grill.md" \
  "Do not** Write/Edit product source" \
  "grill mode must forbid product mutation until confirm"
assert_file_not_contains \
  "$repo_root/workflows/modes/grill.md" \
  "CONTEXT.md as governing authority" \
  "grill mode must not promote CONTEXT.md as authority"
if [[ -d "$repo_root/skills/helix-grill" || -d "$repo_root/skills/grill-me" ]]; then
  fail "must not add public helix-grill or grill-me skill directories"
fi
assert_file_contains \
  "$repo_root/workflows/modes/polish.md" \
  "Treat \"works\", \"correct\", \"complete\", \"aligned\", or similar adjectives" \
  "polish mode must reject vague non-measurable acceptance wording"
assert_file_contains \
  "$repo_root/docs/helix/02-design/contracts/CONTRACT-001-ddx-helix-boundary.md" \
  "HELIX-authored execution beads must make success machine-auditable." \
  "CONTRACT-001 must retain machine-auditable bead success criteria"

# Assert every path SKILL.md instructs the runtime to load actually exists in
# the shipped tree. Catches drift like "SKILL.md references library/foo.yml
# but only a research-fork copy is shipped" — a defect that lets the
# plugin install while leaving the skill unable to load its resources at
# runtime.
uvpy - "$repo_root/skills/helix/SKILL.md" "$repo_root" <<'PYEOF' || fail "SKILL.md references a path that does not exist in the shipped tree"
import re, sys
skill_path, repo_root = sys.argv[1], sys.argv[2]
text = open(skill_path).read()
# Patterns the skill instructs the runtime to load. Only check repo-relative
# paths the agent is told to Read; skip operator-only paths (docs/helix/...
# which lives in the user's project, not the plugin) and in-text examples.
# Source checkouts keep workflows/ as the canonical catalog. Generated plugin
# packages ship a references/ floor beside SKILL.md so §Catalog Resolution
# resolves a graph/template after marketplace installation.
required = {
    "workflows/stop-triggers.yml",
    "workflows/principles.md",
    "workflows/references/work-item-first.md",
    "workflows/concerns/slots.yml",
    "workflows/concerns/verification/practices.md",
    "workflows/concerns/sample-data/practices.md",
    "workflows/graph.yml",
    "workflows/voice.yml",
    "workflows/modes/_authoring.md",
    "workflows/modes/_report.md",
}
import os, glob
# Mode contracts are part of the shipped skill surface: include their text.
for _m in glob.glob(os.path.join(repo_root, "workflows", "modes", "*.md")):
    text += "\n" + open(_m, encoding="utf-8").read()
missing = [p for p in required if not os.path.exists(os.path.join(repo_root, p))]
# Also assert each path appears verbatim in SKILL.md — guards against the
# reverse drift (we ship a file, SKILL.md stops referencing it).
not_referenced = [p for p in required if p not in text]
if missing:
    print(f"SHIPPING DEFECT — SKILL.md references these paths but they do not exist in the shipped tree: {missing}", file=sys.stderr)
if not_referenced:
    print(f"DRIFT — these paths exist in the shipped tree but are no longer referenced by SKILL.md: {not_referenced}", file=sys.stderr)
sys.exit(1 if (missing or not_referenced) else 0)
PYEOF

# Mode contracts are the only procedure layer; do not reintroduce a parallel one.
[[ ! -e "$repo_root/workflows/actions" ]] || fail "workflows/actions/ must not exist; put mode contracts under workflows/modes/"
if find "$repo_root/workflows/activities" -maxdepth 2 -name actions -print -quit | grep -q .; then
  fail "workflows/activities/*/actions/ must not exist; put prompts under artifacts/ or workflows/modes/"
fi

# Mode table <-> mode files: every routed mode has a workflows/modes/<mode>.md
# contract and every non-underscore mode file is routed.
uvpy - "$repo_root/skills/helix/SKILL.md" "$repo_root/workflows/modes" <<'PYEOF' || fail "routing table and workflows/modes/ disagree"
import os, re, sys
skill, modes_dir = sys.argv[1], sys.argv[2]
text = open(skill, encoding="utf-8").read()
sec = re.search(r"^## Routing Rules\n(.*?)^## ", text, re.S | re.M)
if not sec:
    print("Routing Rules section missing", file=sys.stderr); sys.exit(1)
routed = set()
for line in sec.group(1).splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) == 2 and cells[0] not in ("User intent",) and not set(cells[0]) <= set("-: "):
        routed.add(cells[1])
files = {f[:-3] for f in os.listdir(modes_dir) if f.endswith(".md") and not f.startswith("_")}
missing = routed - files
unrouted = files - routed
if missing or unrouted:
    if missing: print(f"routed modes without a contract file: {sorted(missing)}", file=sys.stderr)
    if unrouted: print(f"mode files not in the routing table: {sorted(unrouted)}", file=sys.stderr)
    sys.exit(1)
# The shared contracts are named once in SKILL.md; routed modes are not
# enumerated in prose (the routing table and the directory are the source).
for f in ("_authoring", "_report"):
    if not os.path.exists(os.path.join(modes_dir, f"{f}.md")):
        print(f"missing shared contract workflows/modes/{f}.md", file=sys.stderr); sys.exit(1)
    if f"workflows/modes/{f}.md" not in text:
        print(f"SKILL.md does not name workflows/modes/{f}.md under Mode Contracts", file=sys.stderr); sys.exit(1)
PYEOF

# Catalog drift: SKILL.md points at graph.yml for the artifact-type listing
# instead of carrying a table, so graph.yml nodes must match the artifact-type
# directories under workflows/activities/*/artifacts/ exactly.
uvpy - "$repo_root/skills/helix/SKILL.md" "$repo_root/workflows/graph.yml" "$repo_root/workflows/activities" <<'PYEOF' || fail "workflows/graph.yml nodes do not match workflows/activities/*/artifacts/"
import os, sys, yaml
skill, graph_path, activities = sys.argv[1:4]
text = open(skill, encoding="utf-8").read()
if "enumerated in `graph.yml`" not in text:
    print("SKILL.md must point at graph.yml for the artifact-type listing", file=sys.stderr); sys.exit(1)
graph = yaml.safe_load(open(graph_path, encoding="utf-8"))
listed = {}
for node in graph.get("nodes", []):
    listed.setdefault(node["activity"], set()).add(node["id"])
actual = {}
for act in sorted(os.listdir(activities)):
    art = os.path.join(activities, act, "artifacts")
    if os.path.isdir(art):
        actual[act] = {d for d in os.listdir(art) if os.path.isdir(os.path.join(art, d))}
errors = []
for act in sorted(set(listed) | set(actual)):
    missing = actual.get(act, set()) - listed.get(act, set())
    extra = listed.get(act, set()) - actual.get(act, set())
    if missing: errors.append(f"{act}: graph.yml omits {sorted(missing)}")
    if extra: errors.append(f"{act}: graph.yml lists nonexistent {sorted(extra)}")
if errors:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
PYEOF

# workflows/graph.yml drift: regenerate from meta.yml into a temp file and diff
# against the committed copy. Catches "meta.yml relationships.informs changed
# but graph.yml wasn't regenerated."
graph_tmp="$(mktemp)"
uvpy - "$repo_root" "$graph_tmp" <<'PYEOF' || fail "workflows/graph.yml is stale — run scripts/generate_graph.py"
import subprocess, sys, shutil, os, filecmp
repo_root, tmp = sys.argv[1], sys.argv[2]
# Run generator with output redirected to tmp via env-side-channel: easiest is
# to invoke it normally then move the result.
backup = tmp + ".committed"
shutil.copy(os.path.join(repo_root, "workflows", "graph.yml"), backup)
subprocess.check_call([sys.executable, os.path.join(repo_root, "scripts", "generate_graph.py")],
                      stderr=subprocess.DEVNULL)
generated = os.path.join(repo_root, "workflows", "graph.yml")
if not filecmp.cmp(backup, generated, shallow=False):
    # Restore committed version so the working tree isn't dirtied by the check.
    shutil.copy(backup, generated)
    print("DRIFT: workflows/graph.yml does not match what scripts/generate_graph.py would emit from current meta.yml", file=sys.stderr)
    sys.exit(1)
PYEOF
rm -f "$graph_tmp" "$graph_tmp.committed"

# The references floor is generated package output, not source. Build the
# package into a temp dir and verify that its floor is an exact copy of the
# workflows/ catalog. Run the graph generator first so the floor's graph.yml is
# compared against freshly-generated workflows/graph.yml.
[[ ! -e "$repo_root/skills/helix/references" ]] || \
  fail "skills/helix/references/ is generated package output and must not be committed on main"
ref_tmp="$(mktemp -d)"
pkg_tmp="$(mktemp -d)"
if ! uvpy "$repo_root/scripts/sync_references.py" "$ref_tmp" >/dev/null; then
  rm -rf "$ref_tmp" "$pkg_tmp"
  fail "sync_references.py failed"
fi
if ! bash "$repo_root/scripts/build-plugin-package.sh" --out "$pkg_tmp" >/dev/null; then
  rm -rf "$ref_tmp" "$pkg_tmp"
  fail "build-plugin-package.sh failed"
fi
if ! diff -r "$ref_tmp" "$pkg_tmp/helix/skills/helix/references" >/dev/null 2>&1; then
  rm -rf "$ref_tmp" "$pkg_tmp"
  fail "generated plugin package references/ is out of sync with workflows/ — run: bash scripts/build-plugin-package.sh"
fi
rm -rf "$ref_tmp" "$pkg_tmp"

# Portability gate (PRD R-4, success metric "zero runtime-specific commands in
# skill body"): the routing skill must not name a runtime's tracker vocabulary,
# host-specific invocation commands, or test-bench machinery. Runtimes own
# execution; the bench is evidence, not contract.
uvpy - "$repo_root/skills/helix/SKILL.md" <<'PYEOF' || fail "SKILL.md carries runtime-specific or bench-specific language (PRD R-4)"
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
body = text[text.find("\n---\n", 4) + 5:]
banned = {
    r"\bbeads?\b": "tracker vocabulary `bead` (say work item)",
    r"\bbench\b|\bgrader": "bench machinery",
    r"\bmatcher\b": "bench matcher references",
    r"claude -p|codex exec": "host invocation commands",
    r"\btool_use\b": "host tool-call vocabulary",
    r"\bverbatim\b": "verbatim-output doctrine",
    r"CLAUDE_PLUGIN_ROOT|GROK_PLUGIN_ROOT": "host plugin env variables (say: a plugin root the host exposes)",
}
# Host tool names are banned outside code fences and outside the single
# optional mapping sentence, marked `host tool names:`. A portable skill
# that uses no host tool names needs no mapping sentence.
tool_names = re.compile(r"\b(Bash|Write|Edit)\b")
hits = []
for pattern, why in banned.items():
    for m in re.finditer(pattern, body):
        line = body.count("\n", 0, m.start()) + 1
        hits.append(f"  line {line}: {m.group(0)!r} ({why})")
in_fence = False
mapping_lines = 0
for i, line in enumerate(body.splitlines(), 1):
    if line.startswith("```"):
        in_fence = not in_fence
        continue
    if in_fence:
        continue
    if "host tool names:" in line:
        mapping_lines += 1
        continue
    for m in tool_names.finditer(line):
        hits.append(f"  line {i}: {m.group(0)!r} (host tool name; say file write/edit or shell command)")
if mapping_lines > 1:
    hits.append(f"  expected at most one `host tool names:` mapping sentence, found {mapping_lines}")
if hits:
    print("SKILL.md portability violations:", file=sys.stderr)
    print("\n".join(hits), file=sys.stderr)
    sys.exit(1)
PYEOF

# Canonical SKILL.md frontmatter check: enforce agentskills.io spec AND the
# runtime-specific limits we hit in benchmarking:
#   - codex: description max 1024 chars (HARD: codex refuses to load over)
#   - claude-code: 1024 recommended
# v0.2.2 of helix had a 1670-char description that broke every codex
# routing-eval call. This guard catches that class of regression.
#
# Targets the canonical install at skills/helix/SKILL.md (post canonical-
# promotion; the methodology-* research fork was removed).
uvpy - "$repo_root" <<'PYEOF' || fail "canonical SKILL.md frontmatter check failed"
import sys, yaml, glob, os
repo_root = sys.argv[1]
patterns = [
    os.path.join(repo_root, "skills", "*", "SKILL.md"),
]
errors = []
checked = 0
for pat in patterns:
    for path in glob.glob(pat):
        checked += 1
        text = open(path).read()
        if not text.startswith("---\n"):
            errors.append(f"{path}: missing frontmatter")
            continue
        end = text.find("\n---\n", 4)
        if end == -1:
            errors.append(f"{path}: unterminated frontmatter")
            continue
        try:
            fm = yaml.safe_load(text[4:end])
        except yaml.YAMLError as e:
            errors.append(f"{path}: YAML parse error: {e}")
            continue
        if not isinstance(fm, dict):
            errors.append(f"{path}: frontmatter is not a mapping")
            continue
        name = fm.get("name", "")
        desc = fm.get("description", "")
        expected_name = os.path.basename(os.path.dirname(path))
        if name != expected_name:
            errors.append(f"{path}: name '{name}' != dir basename '{expected_name}'")
        if not desc:
            errors.append(f"{path}: description is empty")
            continue
        n = len(desc)
        if n > 1024:
            errors.append(f"{path}: description {n} chars exceeds 1024 (codex hard limit, claude-code recommended limit)")
        if n < 1:
            errors.append(f"{path}: description must be 1..1024 chars (got {n})")
        # Router body byte-budget ratchet: keep SKILL.md a lean router with
        # progressive disclosure into workflows/modes/ and workflows/references/,
        # staying well below Antigravity's 24,000-byte skill body load cap.
        body_bytes = len(text[end + 5:].encode("utf-8"))
        max_body_bytes = 14000
        if body_bytes > max_body_bytes:
            errors.append(
                f"{path}: body is {body_bytes} bytes, exceeding the {max_body_bytes}-byte router budget "
                "(move conditional/authoring detail into workflows/modes/ or workflows/references/)"
            )
print(f"checked {checked} canonical SKILL.md file(s)")
if errors:
    for e in errors:
        print(f"  FAIL: {e}", file=sys.stderr)
    sys.exit(1)
PYEOF

printf 'validated %d HELIX skills\n' "${#expected_skills[@]}"
