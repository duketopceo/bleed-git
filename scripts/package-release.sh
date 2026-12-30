#!/usr/bin/env bash
set -euo pipefail

VERSION="${1:-v0.1.0}"
WITH_BINARY="${2:-}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIST="$ROOT/dist"
BLOOD_BIN="${BLOOD_BIN:-$HOME/.blood/bin/blood}"

mkdir -p "$DIST"
SRC_ARCHIVE="$DIST/bleed-git-${VERSION}-src.tar.gz"

echo "Building source archive: $SRC_ARCHIVE"
git -C "$ROOT" archive --format=tar.gz --prefix="bleed-git-${VERSION}/" -o "$SRC_ARCHIVE" HEAD

echo "Verifying source archive unpacks and builds cleanly..."
TMP_VERIFY="$(mktemp -d "${TMPDIR:-/tmp}/bleed-pkg-verify.XXXXXX")"
trap 'rm -rf "$TMP_VERIFY"' EXIT
tar xzf "$SRC_ARCHIVE" -C "$TMP_VERIFY"
(
  cd "$TMP_VERIFY/bleed-git-${VERSION}"
  "$BLOOD_BIN" build packages/git_cli/main.blood -o bin/git
  ./bin/git --version
)

if [[ "$WITH_BINARY" == "--with-binary" ]]; then
  ARCH="$(uname -s | tr '[:upper:]' '[:lower:]')-$(uname -m)"
  BIN_STAGE="$TMP_VERIFY/bleed-git-${VERSION}-${ARCH}"
  mkdir -p "$BIN_STAGE"
  cp "$TMP_VERIFY/bleed-git-${VERSION}/bin/git" "$BIN_STAGE/bleed-git"
  cp "$ROOT/LICENSE" "$ROOT/README.md" "$ROOT/THIRD-PARTY-NOTICES.md" "$BIN_STAGE/"
  BIN_ARCHIVE="$DIST/bleed-git-${VERSION}-${ARCH}.tar.gz"
  tar czf "$BIN_ARCHIVE" -C "$TMP_VERIFY" "bleed-git-${VERSION}-${ARCH}"
  echo "Built verified binary archive: $BIN_ARCHIVE"
fi

(
  cd "$DIST"
  shasum -a 256 bleed-git-"${VERSION}"-*.tar.gz > SHA256SUMS
  shasum -a 256 -c SHA256SUMS
)

echo "Release artifacts ready in $DIST:"
ls -lh "$DIST"
