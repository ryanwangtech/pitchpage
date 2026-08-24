#!/usr/bin/env bash
# Rebuild the Sunrise Cafe demo in both themes and screenshot each one
# into assets/theme-<name>.png (used by the README). Fully offline;
# needs Google Chrome for the headless capture.
set -euo pipefail
cd "$(dirname "$0")/.."

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BUILD_DIR="$(mktemp -d)"
trap 'rm -rf "$BUILD_DIR"' EXIT

cp pitchpage.toml.example demo/pitchpage.toml
mkdir -p assets

for theme in clean bold; do
  uv run pitchpage build demo/sunrise_cafe.json --theme "$theme" \
    -o "$BUILD_DIR/$theme" --config demo/pitchpage.toml
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars \
    --window-size=1280,1600 --virtual-time-budget=2000 \
    --screenshot="assets/theme-$theme.png" \
    "file://$BUILD_DIR/$theme/index.html"
  # Keep the README lightweight: downscale anything over ~400 KB.
  if [ "$(stat -f%z "assets/theme-$theme.png")" -gt 400000 ]; then
    sips -Z 900 "assets/theme-$theme.png" >/dev/null
  fi
done

ls -lgo assets
