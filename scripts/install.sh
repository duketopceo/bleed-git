#!/usr/bin/env sh
# Bleed-Git installer — installs `bleed-git` into ~/.local/bin without shadowing stock `git`.
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/duketopceo/bleed-git/main/scripts/install.sh | sh
#   ./scripts/install.sh [--prefix DIR] [--version TAG] [--from-source] [--as-git] [--uninstall]
set -eu

REPO="${BLEED_GIT_REPO:-duketopceo/bleed-git}"
VERSION="${BLEED_GIT_VERSION:-v0.3.0}"
PREFIX="${BLEED_GIT_PREFIX:-$HOME/.local/bin}"
BLOOD_BIN="${BLOOD_BIN:-$HOME/.blood/bin/blood}"
FROM_SOURCE=0
AS_GIT=0
UNINSTALL=0

usage() {
  cat <<EOF
Usage: install.sh [OPTIONS]

Install Bleed-Git into <prefix>/bleed-git (default: ~/.local/bin/bleed-git).

Options:
  --prefix DIR     Installation directory (default: ~/.local/bin)
  --version TAG    Release tag to install (default: ${VERSION})
  --from-source    Build from source with pinned Blood 0.0.23 instead of downloading binary
  --as-git         Also symlink <prefix>/git -> bleed-git (shadows stock git on PATH)
  --uninstall      Remove installed bleed-git (and git symlink if pointing to bleed-git)
  -h, --help       Show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --prefix)
      shift
      [ $# -gt 0 ] || { echo "error: --prefix requires a directory" >&2; exit 2; }
      PREFIX="$1"
      ;;
    --prefix=*)
      PREFIX="${1#--prefix=}"
      ;;
    --version)
      shift
      [ $# -gt 0 ] || { echo "error: --version requires a tag" >&2; exit 2; }
      VERSION="$1"
      ;;
    --version=*)
      VERSION="${1#--version=}"
      ;;
    --from-source)
      FROM_SOURCE=1
      ;;
    --as-git)
      AS_GIT=1
      ;;
    --uninstall)
      UNINSTALL=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "error: unknown option '$1'" >&2
      usage >&2
      exit 2
      ;;
  esac
  shift
done

sha256_check() {
  file="$1"
  sums="$2"
  base="$(basename "$file")"
  expected="$(awk -v f="$base" '$2 == f || $2 == "*" f { print $1; exit }' "$sums")"
  if [ -z "$expected" ]; then
    echo "error: checksum for $base not found in SHA256SUMS" >&2
    return 1
  fi
  if command -v shasum >/dev/null 2>&1; then
    actual="$(shasum -a 256 "$file" | awk '{ print $1 }')"
  elif command -v sha256sum >/dev/null 2>&1; then
    actual="$(sha256sum "$file" | awk '{ print $1 }')"
  else
    echo "error: neither shasum nor sha256sum found for verification" >&2
    return 1
  fi
  if [ "$actual" != "$expected" ]; then
    echo "error: SHA-256 mismatch for $base (expected $expected, got $actual)" >&2
    return 1
  fi
}

if [ "$UNINSTALL" -eq 1 ]; then
  if [ -e "$PREFIX/bleed-git" ] || [ -L "$PREFIX/bleed-git" ]; then
    rm -f "$PREFIX/bleed-git"
    echo "Removed $PREFIX/bleed-git"
  else
    echo "Not installed at $PREFIX/bleed-git"
  fi
  if [ -L "$PREFIX/git" ]; then
    target="$(readlink "$PREFIX/git" || true)"
    case "$target" in
      bleed-git|"$PREFIX/bleed-git")
        rm -f "$PREFIX/git"
        echo "Removed $PREFIX/git"
        ;;
    esac
  fi
  exit 0
fi

OS="$(uname -s | tr '[:upper:]' '[:lower:]')"
ARCH="$(uname -m)"
PLATFORM="${OS}-${ARCH}"

TMPDIR_WORK="$(mktemp -d "${TMPDIR:-/tmp}/bleed-git-install.XXXXXX")"
cleanup() { rm -rf "$TMPDIR_WORK"; }
trap cleanup EXIT INT TERM

mkdir -p "$PREFIX"

# If invoked from a local Bleed-Git checkout with --from-source, build directly.
SCRIPT_DIR="$(cd "$(dirname "$0")" 2>/dev/null && pwd || true)"
LOCAL_ROOT=""
if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/../packages/git_cli/main.blood" ]; then
  LOCAL_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
fi

INSTALLED_BIN=""

if [ "$FROM_SOURCE" -eq 0 ] && [ "$PLATFORM" = "darwin-arm64" ]; then
  ASSET="bleed-git-${VERSION}-${PLATFORM}.tar.gz"
  BASE_URL="https://github.com/${REPO}/releases/download/${VERSION}"
  echo "Downloading ${ASSET} from ${REPO} (${VERSION})..."
  if curl -fsSL "${BASE_URL}/${ASSET}" -o "${TMPDIR_WORK}/${ASSET}" \
     && curl -fsSL "${BASE_URL}/SHA256SUMS" -o "${TMPDIR_WORK}/SHA256SUMS"; then
    sha256_check "${TMPDIR_WORK}/${ASSET}" "${TMPDIR_WORK}/SHA256SUMS"
    tar -xzf "${TMPDIR_WORK}/${ASSET}" -C "${TMPDIR_WORK}"
    CAND="${TMPDIR_WORK}/bleed-git-${VERSION}-${PLATFORM}/bleed-git"
    if [ -f "$CAND" ]; then
      INSTALLED_BIN="$CAND"
    fi
  else
    echo "Prebuilt binary unavailable for ${PLATFORM}; falling back to source build." >&2
  fi
fi

if [ -z "$INSTALLED_BIN" ]; then
  if [ ! -x "$BLOOD_BIN" ]; then
    if command -v blood >/dev/null 2>&1; then
      BLOOD_BIN="$(command -v blood)"
    else
      echo "error: Blood 0.0.23 compiler not found at $BLOOD_BIN (needed to build from source on ${PLATFORM})" >&2
      echo "Install Blood 0.0.23 first: https://github.com/anomalyco/blood/releases/tag/v0.0.23" >&2
      exit 1
    fi
  fi
  if [ -n "$LOCAL_ROOT" ]; then
    echo "Building Bleed-Git from local checkout ($LOCAL_ROOT)..."
    (cd "$LOCAL_ROOT" && "$BLOOD_BIN" build packages/git_cli/main.blood -o "${TMPDIR_WORK}/bleed-git")
    INSTALLED_BIN="${TMPDIR_WORK}/bleed-git"
  else
    SRC_ASSET="bleed-git-${VERSION}-src.tar.gz"
    BASE_URL="https://github.com/${REPO}/releases/download/${VERSION}"
    echo "Downloading source archive ${SRC_ASSET}..."
    curl -fsSL "${BASE_URL}/${SRC_ASSET}" -o "${TMPDIR_WORK}/${SRC_ASSET}"
    curl -fsSL "${BASE_URL}/SHA256SUMS" -o "${TMPDIR_WORK}/SHA256SUMS"
    sha256_check "${TMPDIR_WORK}/${SRC_ASSET}" "${TMPDIR_WORK}/SHA256SUMS"
    tar -xzf "${TMPDIR_WORK}/${SRC_ASSET}" -C "${TMPDIR_WORK}"
    SRC_DIR="${TMPDIR_WORK}/bleed-git-${VERSION}"
    echo "Building Bleed-Git with $BLOOD_BIN..."
    (cd "$SRC_DIR" && "$BLOOD_BIN" build packages/git_cli/main.blood -o "${TMPDIR_WORK}/bleed-git")
    INSTALLED_BIN="${TMPDIR_WORK}/bleed-git"
  fi
fi

install -m 0755 "$INSTALLED_BIN" "$PREFIX/bleed-git"
echo "Installed bleed-git -> $PREFIX/bleed-git"

if [ "$AS_GIT" -eq 1 ]; then
  ln -sf bleed-git "$PREFIX/git"
  echo "Linked $PREFIX/git -> bleed-git"
fi

case ":${PATH:-}:" in
  *":${PREFIX}:"*) ;;
  *) echo "Add to PATH: export PATH=\"${PREFIX}:\$PATH\"" ;;
esac

echo ""
"$PREFIX/bleed-git" doctor
