#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

[ -f .innsigle/config.json ] || {
  echo "ERROR: .innsigle/config.json not found (it is committed; are you in the repo?)" >&2
  exit 1
}
case " $* " in
  *" --role build "*) ;;
  *) command -v op >/dev/null || echo "note: 1Password CLI (op) not found; curated pages will be skipped" >&2 ;;
esac

exec bash scripts/innsigle-cli.sh seal --all "$@"
