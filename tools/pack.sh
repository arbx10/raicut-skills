#!/bin/sh
# Build dist/<name>.zip for every skill. POSIX sh and zip.
# Each zip holds the skill folder at the top level, plus the repo's LICENSE and CREDITS.md.
# Usage: sh tools/pack.sh        (run from the repo root)

set -eu
for f in LICENSE CREDITS.md; do
    [ -f "$f" ] || { echo "pack: $f is missing at the repo root. Run python3 tools/credits.py"; exit 1; }
done
here=$(pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p dist
for d in skills/*/; do
    name=$(basename "$d")
    cp -R "skills/$name" "$work/$name"
    cp LICENSE CREDITS.md "$work/$name/"
    rm -f "dist/$name.zip"
    (cd "$work" && zip -q -r -X "$here/dist/$name.zip" "$name" -x '*/.DS_Store')
    echo "packed $name"
done
