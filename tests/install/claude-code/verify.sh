#!/usr/bin/env bash

set -euo pipefail

SHARED_VERIFY="/workspace/helix/tests/install/shared/verify-skill-layout.sh"

if [[ "${TEST_PUBLISHED:-}" == "1" || "${TEST_LOCAL_MARKETPLACE:-}" == "1" ]]; then
  SKILL_ROOT="$(ls -d "$HOME"/.claude/plugins/cache/*/helix/*/skills/helix 2>/dev/null | head -1)"
  if [[ -z "$SKILL_ROOT" ]]; then
    SKILL_ROOT="$(ls -d "$HOME"/.claude/plugins/cache/*/skills/helix 2>/dev/null | head -1)"
  fi
  if [[ -z "$SKILL_ROOT" ]]; then
    echo "FAIL: no skill found under ~/.claude/plugins/cache/"
    echo "contents of ~/.claude/plugins/cache/:"
    find "$HOME/.claude/plugins/cache/" -maxdepth 4 2>/dev/null || echo "(cache dir missing)"
    exit 1
  fi
  echo "→ skill resolved at: $SKILL_ROOT"
  echo "→ claude plugin list:"
  claude plugin list 2>&1
  if claude plugin list 2>&1 | grep -q "failed to load"; then
    echo "FAIL: plugin list reports 'failed to load'"
    exit 1
  fi
else
  SKILL_ROOT="/workspace/helix/skills/helix"
fi

echo "→ static layout checks"
bash "$SHARED_VERIFY" "$SKILL_ROOT"

echo
echo "→ init-JSON load probe (asserts plugin loads + helix:helix registers)"
have_real_auth=0
PROBE_ENV=()
if [[ -n "${ANTHROPIC_API_KEY:-}" || -f "$HOME/.claude/.credentials.json" ]]; then
  have_real_auth=1
else
  PROBE_ENV=(env ANTHROPIC_API_KEY="sk-ant-api03-ci-dummy-no-real-key-needed")
fi
PROBE_OUT="$(mktemp)"
PLUGIN_DIR_ARG=""
if [[ "${TEST_PUBLISHED:-}" != "1" && "${TEST_LOCAL_MARKETPLACE:-}" != "1" ]]; then
  PLUGIN_DIR_ARG="--plugin-dir /workspace/helix"
fi
set +e
echo "ack" | "${PROBE_ENV[@]}" timeout 90 claude $PLUGIN_DIR_ARG -p --output-format stream-json --verbose \
  >"$PROBE_OUT" 2>&1
RC=$?
set -e
INIT_LINE="$(grep '"subtype":"init"' "$PROBE_OUT" | head -1 || true)"
if [[ -z "$INIT_LINE" ]]; then
  if [[ "$have_real_auth" == "1" ]]; then
    echo "FAIL: no init line in claude -p output (rc=$RC)"
    head -20 "$PROBE_OUT"
    rm -f "$PROBE_OUT"
    exit 1
  fi
  echo "SKIP: claude emitted no init event under a dummy key (rc=$RC) — static + manifest"
  echo "      checks already gate parse defects; missing auth is not treated as a failure"
  head -20 "$PROBE_OUT"
  rm -f "$PROBE_OUT"
else
  uv run --quiet --no-project python - "$INIT_LINE" <<'PY' || { rm -f "$PROBE_OUT"; exit 1; }
import json, sys
init = json.loads(sys.argv[1])
plugins = init.get("plugins", [])
skills = init.get("skills", [])
mcp = init.get("mcp_servers", [])
helix_plugin = [p for p in plugins if p.get("name") == "helix"]
if not helix_plugin:
    print(f"FAIL: plugins[] missing helix (got: {[p.get('name') for p in plugins]})", file=sys.stderr)
    sys.exit(1)
if "helix:helix" not in skills:
    print(f"FAIL: skills[] missing helix:helix (got: {skills})", file=sys.stderr)
    sys.exit(1)
helix_mcp_failed = [s for s in mcp if s.get("name", "").startswith("plugin:helix:") and s.get("status") == "failed"]
if helix_mcp_failed:
    print(f"FAIL: plugin's MCP servers failed to load: {[s['name'] for s in helix_mcp_failed]}", file=sys.stderr)
    sys.exit(1)
print(f"ok: plugin helix registered, helix:helix skill loaded, {len(mcp)} MCP server(s) ok")
PY
  rm -f "$PROBE_OUT"
fi

if [[ "${TEST_FUNCTIONAL:-}" == "1" ]]; then
  if [[ -z "${ANTHROPIC_API_KEY:-}" ]]; then
    echo "FAIL: TEST_FUNCTIONAL=1 but ANTHROPIC_API_KEY not set"
    exit 1
  fi
  echo
  echo "→ LLM functional check: ask Claude to list HELIX modes"
  PLUGIN_DIR_ARG=""
  if [[ "${TEST_PUBLISHED:-}" != "1" && "${TEST_LOCAL_MARKETPLACE:-}" != "1" ]]; then
    PLUGIN_DIR_ARG="--plugin-dir /workspace/helix"
  fi
  RESPONSE="$(echo 'List the HELIX routing modes you can route to. Be concise.' | claude $PLUGIN_DIR_ARG -p 2>&1)"
  echo "response excerpt:"
  echo "$RESPONSE" | head -20
  EXPECTED=("align" "frame" "evolve" "review" "design")
  MISSING=()
  for mode in "${EXPECTED[@]}"; do
    grep -qiF "$mode" <<<"$RESPONSE" || MISSING+=("$mode")
  done
  if (( ${#MISSING[@]} > 0 )); then
    echo "FAIL: response missing expected modes: ${MISSING[*]}"
    exit 1
  fi
  echo "ok: response names align/frame/evolve/review/design"
fi

echo
echo "claude-code scenario: PASS"
