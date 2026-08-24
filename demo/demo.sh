#!/usr/bin/env bash
# Build the fictional Sunrise Cafe in both themes. Fully offline.
set -euo pipefail
cd "$(dirname "$0")/.."

cp pitchpage.toml.example demo/pitchpage.toml

uv run pitchpage build demo/sunrise_cafe.json --theme clean -o demo/out-clean --config demo/pitchpage.toml
uv run pitchpage build demo/sunrise_cafe.json --theme bold -o demo/out-bold --config demo/pitchpage.toml

echo
grep -o '<title>.*</title>' demo/out-clean/index.html
grep -o '<title>.*</title>' demo/out-bold/index.html
echo
ls -lgo demo/out-clean
echo
echo "Preview it: uv run pitchpage serve demo/out-clean"
