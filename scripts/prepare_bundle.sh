#!/usr/bin/env bash
# Assemble the historical WP4 training layout from a clean Linux checkout.
# Usage: bash scripts/prepare_bundle.sh /path/to/a/new/directory
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$(realpath -m -- "${1:?Provide a new directory outside the repository}")"
case "$DEST/" in
    "$REPO/"*) echo "Choose a directory outside the repository" >&2; exit 1 ;;
esac
NAME="$(basename "$DEST")"
SRC="$REPO/experiments/wp4-v3-direct/code/wp4v3_bundle_20261216d"
OVL="$REPO/experiments/wp4-v4-pilot/code/overlay"
test -f "$OVL/Towards_Robuster_3DGS/robust3dgs/v4p/real_errors_v6.py" || { echo "Missing round 4 files" >&2; exit 1; }
mkdir -p -- "$(dirname "$DEST")"
mkdir -- "$DEST"  # Refuse to replace an existing directory.
cp -r "$SRC/." "$DEST/"
find "$DEST" -type f -exec sed -i 's/\r$//' {} +
if ! (cd "$DEST" && sha256sum -c --quiet MANIFEST.sha256); then
  echo "FAIL: the LF copy of bundle d does not match its MANIFEST.sha256" >&2; exit 1
fi
mv "$DEST/MANIFEST.sha256" "$DEST/MANIFEST_bundle_d.sha256"
mv "$DEST/CODE_VERSION.txt" "$DEST/CODE_VERSION_bundle_d.txt"

changed=(); added=()
if [ -d "$OVL" ]; then
  while IFS= read -r -d '' f; do
    rel="${f#"$OVL"/}"
    if [ -e "$DEST/$rel" ]; then changed+=("$rel"); else added+=("$rel"); fi
    mkdir -p "$DEST/$(dirname "$rel")"
    tr -d '\r' < "$f" > "$DEST/$rel"
  done < <(find "$OVL" -type f -print0 | sort -z)
fi

{
  echo "bundle: $NAME (WP4 round-4 pilot, built $(date '+%Y-%m-%d %H:%M %Z') by scripts/prepare_bundle.sh)"
  echo "based on: wp4v3_bundle_20261216d (round 3), LF copy checked against its MANIFEST.sha256 (kept as MANIFEST_bundle_d.sha256)"
  echo "overlay: experiments/wp4-v4-pilot/code/overlay (git $(cd "$REPO" && git rev-parse --short HEAD 2>/dev/null || echo unknown))"
  echo "changed against bundle d (${#changed[@]}):"; for r in "${changed[@]}"; do echo "  $r"; done
  echo "added (${#added[@]}):"; for r in "${added[@]}"; do echo "  $r"; done
  echo "env: conda r3dgs-sfw (original WSL environment); use: PYTHONPATH=<bundle>/Towards_Robuster_3DGS PYTHONDONTWRITEBYTECODE=1"
} > "$DEST/CODE_VERSION.txt"

(cd "$DEST" && find . -type f ! -name MANIFEST.sha256 -print0 | sort -z | xargs -0 sha256sum > MANIFEST.sha256)
chmod -R a-w "$DEST"
echo "built $DEST: ${#changed[@]} changed, ${#added[@]} added, $(wc -l < "$DEST/MANIFEST.sha256") files in MANIFEST.sha256"
