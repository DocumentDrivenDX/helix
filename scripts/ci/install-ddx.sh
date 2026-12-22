#!/usr/bin/env bash
# Install DDx in CI from a release tag: pin install.sh to the tag ref and verify
# integrity against the release-published install.sh.sha256 when present.
set -euo pipefail

: "${GH_TOKEN:?GH_TOKEN is required to resolve the latest ddx release tag}"

DDX_REPO="${DDX_REPO:-DocumentDrivenDX/ddx}"

digest_file() {
  local file="$1"
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "${file}" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "${file}" | awk '{print $1}'
  else
    echo "sha256sum or shasum is required to verify install.sh" >&2
    exit 1
  fi
}

validate_tag() {
  local tag="$1"
  case "${tag}" in
    v[0-9]*.[0-9]*.[0-9]*) return 0 ;;
    *)
      echo "Invalid ddx release tag: ${tag}" >&2
      exit 1
      ;;
  esac
}

resolve_tag() {
  if [ -n "${DDX_TAG:-}" ]; then
    echo "${DDX_TAG}"
    return
  fi
  local tag
  tag=$(curl -fsSL -H "Authorization: Bearer ${GH_TOKEN}" \
    "https://api.github.com/repos/${DDX_REPO}/releases/latest" \
    | grep '"tag_name"' | sed 's/.*"tag_name": *"\([^"]*\)".*/\1/')
  if [ -z "${tag}" ]; then
    echo "Could not resolve latest ddx release tag" >&2
    exit 1
  fi
  echo "${tag}"
}

verify_install_sh() {
  local install_path="$1"
  local tag="$2"
  local checksum_url="https://github.com/${DDX_REPO}/releases/download/${tag}/install.sh.sha256"
  local checksum_file
  checksum_file="$(mktemp)"
  trap 'rm -f "${checksum_file}"' RETURN

  if curl -fsSL -o "${checksum_file}" "${checksum_url}" 2>/dev/null && [ -s "${checksum_file}" ]; then
    local expected actual
    expected=$(awk '{print $1}' "${checksum_file}")
    actual=$(digest_file "${install_path}")
    if [ "${expected}" != "${actual}" ]; then
      echo "install.sh checksum mismatch for release ${tag}" >&2
      exit 1
    fi
    echo "Verified install.sh against release checksum for ${tag}" >&2
    return 0
  fi

  # Older releases may lack install.sh.sha256; confirm the downloaded script matches the tag ref.
  local api_path ref_digest download_digest ref_file
  ref_file="$(mktemp)"
  trap 'rm -f "${checksum_file}" "${ref_file}"' RETURN
  curl -fsSL -H "Authorization: Bearer ${GH_TOKEN}" -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/${DDX_REPO}/contents/install.sh?ref=${tag}" \
    | uv run python -c'import base64, json, sys; sys.stdout.buffer.write(base64.b64decode(json.load(sys.stdin)["content"]))' \
    >"${ref_file}"
  ref_digest=$(digest_file "${ref_file}")
  download_digest=$(digest_file "${install_path}")
  if [ "${ref_digest}" != "${download_digest}" ]; then
    echo "install.sh does not match tag ${tag} contents from GitHub" >&2
    exit 1
  fi
  echo "Verified install.sh matches tag ${tag} (no release checksum asset yet)" >&2
}

main() {
  local tag install_path workdir
  tag=$(resolve_tag)
  validate_tag "${tag}"

  workdir="$(mktemp -d)"
  install_path="${workdir}/install.sh"
  trap 'rm -rf "${workdir}"' EXIT

  curl -fsSL -o "${install_path}" \
    "https://raw.githubusercontent.com/${DDX_REPO}/${tag}/install.sh"
  verify_install_sh "${install_path}" "${tag}"

  export DDX_VERSION="${tag#v}"
  bash "${install_path}"
}

main "$@"