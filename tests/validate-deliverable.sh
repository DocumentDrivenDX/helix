#!/usr/bin/env bash
# Deliverable gate: the catalog example passes check-deliverable.py and a
# broken script is rejected with the expected check ids.
set -euo pipefail

. "$(dirname "${BASH_SOURCE[0]}")/../scripts/lib/uvpy.sh"
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
checker="$repo_root/skills/helix/scripts/check-deliverable.py"
example="$repo_root/workflows/activities/06-iterate/artifacts/deliverable/example.md"
broken="$repo_root/tests/fixtures/validate-deliverable/broken-deck.md"
fail() { printf 'deliverable validation failed: %s\n' "$*" >&2; exit 1; }
uvpy "$checker" "$example" >/dev/null || fail "catalog deliverable example does not pass check-deliverable.py"
out="$(uvpy "$checker" "$broken" 2>&1 || true)"
for id in title.claim title.slop horizontal_logic vocabulary numbers.sourced visual.generic deck.order render.inspected placeholder; do
  grep -Fq "$id" <<<"$out" || fail "broken fixture should report $id; got: $out"
done
if uvpy "$checker" "$broken" >/dev/null 2>&1; then fail "broken fixture should exit non-zero"; fi
# A record id in a rendered visual cell is vocabulary; the same id in a Sources path is provenance.
ids_dir="$(mktemp -d)"; trap 'rm -rf "$ids_dir"' EXIT
sed 's#business-case.md\#recommendation#SPIKE-001-business-case.md\#recommendation#' "$example" >"$ids_dir/source.md"
uvpy "$checker" "$ids_dir/source.md" >"$ids_dir/out" 2>&1 || fail "a record id in a Sources path should stay valid: $(cat "$ids_dir/out")"
sed 's/steps: Import; Review; Own exceptions/steps: Import SPIKE-001; Review; Own exceptions/' "$example" >"$ids_dir/cell.md"
rc=0; uvpy "$checker" "$ids_dir/cell.md" >"$ids_dir/out" 2>&1 || rc=$?
[ "$rc" = 1 ] && grep -Eq "BLOCKING.*vocabulary.*visual cell uses HELIX vocabulary 'SPIKE-001'" "$ids_dir/out" \
  || fail "a record id in a visual cell should block (exit $rc): $(cat "$ids_dir/out")"
sed 's#columns: Year one line / Amount#columns: Year one line per SPIKE-001 / Amount#' "$example" >"$ids_dir/header.md"
rc=0; uvpy "$checker" "$ids_dir/header.md" >"$ids_dir/out" 2>&1 || rc=$?
[ "$rc" = 1 ] && grep -Eq "BLOCKING.*vocabulary.*visual cell uses HELIX vocabulary 'SPIKE-001'" "$ids_dir/out" \
  || fail "a record id in a table header should block (exit $rc): $(cat "$ids_dir/out")"
uvpy - "$checker" "$repo_root/skills/helix/scripts" "$repo_root/workflows/activities" <<'PYEOF' || fail "record identifiers should be HELIX vocabulary in a deck and prose_slop findings in a document"
import ast, importlib.util, re, sys
from pathlib import Path
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod
cd = load("cd", sys.argv[1]); sr = load("sr", Path(sys.argv[2]) / "style_rules.py")
# Every catalog id prefix and every prefix validate-instance.py maps to a type is a record id.
vi = ast.parse(Path(sys.argv[2], "validate-instance.py").read_text(encoding="utf-8"))
prefixes = next(set(ast.literal_eval(n.value)) for n in vi.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PREFIX_TYPES")
prefixes |= {m for p in Path(sys.argv[3]).glob("*/artifacts/*/meta.yml") for m in re.findall(r"^  prefix: (\w+)", p.read_text(encoding="utf-8"), re.M)}
known = set(sr.RECORD_PREFIXES.split("|")) | set(sr.RECORD_PREFIXES_SHORT.split("|"))
assert prefixes <= known, sorted(prefixes - known)
for rid in ("RISK-004", "DB-001", "ADR-009", "SPIKE-001", "POC-001", "API-001", "TS-001", "FR-004"):
    assert cd.HELIX_VOCAB.search(f"see {rid}"), rid
    assert any(m.startswith("record identifier") for m in sr.prose_slop(f"The owner accepted {rid} last week.")), rid
for text in ("The owner accepted the risk last week.", "Ship FR-4 and US-2 first.", "Build DB-123abc.", "See db-001."):
    assert not sr.prose_slop(text), text
assert not cd.HELIX_VOCAB.search("see db-001"), "record ids are case-sensitive"
assert cd.HELIX_VOCAB.search("see WS-2") and not sr.prose_slop("Done for WS-2.")
assert sr.bold_label("**Option:** x") and sr.bold_label("**Option**: x") and not sr.bold_label("Option: x")
PYEOF
echo "OK: check-deliverable.py passes the catalog example and rejects the broken deck fixture"
