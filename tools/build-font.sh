#!/usr/bin/env bash
# Optional. NOT used by v1 -- v1 ships Roboto only, which is the Android TV system
# font and guaranteed present on the STB, so there is no font risk on the critical path.
#
# Run this only if the design phase adopts a custom display face. It emits a base64
# blob to paste into a @font-face inside index.html. Inlined, not linked: a linked
# font fails in exactly the scenario that matters -- power back, WiFi still down --
# giving a fallback face and a broken layout on the one morning it counts.
#
# Pipeline: variable TTF -> instanced to static axes (so old Chromium never needs
# variable-font support) -> subset to the glyphs actually used -> woff2 -> base64.
#
# Usage:  tools/build-font.sh <font.ttf> "<axis=value ...>" "<glyphs>"
# Example:
#   tools/build-font.sh Archivo.ttf "wght=800 wdth=112" '0123456789: '
set -euo pipefail
cd "$(dirname "$0")"

SRC="${1:?usage: build-font.sh <font.ttf> \"<axis=value ...>\" \"<glyphs>\"}"
AXES="${2:-}"
GLYPHS="${3:-0123456789:. ABCDEFGHIJKLMNOPQRSTUVWXYZ}"
BASE="$(basename "${SRC%.*}")"

if [ ! -d .venv ]; then
  echo "creating tools/.venv"
  python3 -m venv .venv
  .venv/bin/pip install --quiet --upgrade pip
  .venv/bin/pip install --quiet "fonttools[woff]" brotli
fi

mkdir -p fonts

if [ -n "$AXES" ]; then
  echo "instancing $SRC at $AXES"
  # shellcheck disable=SC2086
  .venv/bin/fonttools varLib.instancer -q "$SRC" $AXES -o "fonts/$BASE-static.ttf"
  STATIC="fonts/$BASE-static.ttf"
else
  STATIC="$SRC"
fi

echo "subsetting to: $GLYPHS"
.venv/bin/pyftsubset "$STATIC" \
  --text="$GLYPHS" \
  --flavor=woff2 \
  --layout-features='tnum' \
  --no-hinting \
  --desubroutinize \
  --output-file="fonts/$BASE-subset.woff2"

ls -l "fonts/$BASE-subset.woff2"
base64 -i "fonts/$BASE-subset.woff2" | tr -d '\n' > "fonts/$BASE-subset.b64"

cat <<TXT

Wrote fonts/$BASE-subset.b64 ($(wc -c < "fonts/$BASE-subset.b64") base64 chars).

Paste into the <style> block in index.html:

  @font-face {
    font-family: "$BASE";
    font-display: swap;
    src: url(data:font/woff2;base64,<contents of fonts/$BASE-subset.b64>) format("woff2");
  }

Then put it in front of Roboto in the stack, never instead of it:

  font-family: "$BASE", Roboto, "Helvetica Neue", Arial, sans-serif;

Verify on the actual STB before shipping. A failed load must degrade to Roboto,
never blank the text (DESIGN-GUIDELINES.md §3).
TXT
