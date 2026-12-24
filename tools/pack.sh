#!/bin/sh
# Build dist/<name>.zip for every skill. POSIX sh and zip.
# Each zip holds the skill folder at the top level, plus the repo's LICENSE and CREDITS.md.
# The same files always give the same bytes: order, times and modes are fixed.
# Usage: sh tools/pack.sh        (run from the repo root)

set -eu
for f in LICENSE CREDITS.md; do
    [ -f "$f" ] || { echo "pack: $f is missing at the repo root. Run python3 tools/credits.py"; exit 1; }
done
# cp and zip follow or carry whatever they meet.
# So stop on links, hidden files and scratch files. Stop on a private build too: PRIVATE.md marks one.
odd=$(find skills ! \( -name .DS_Store -type f \) \( -type l -o -name '.*' -o -name '#*#' -o -name '*.bak' -o -name '*.orig' -o -name '*~' -o -name '*.sw?' -o -name '*.log' -o -name '[Pp][Rr][Ii][Vv][Aa][Tt][Ee].[Mm][Dd]' \))
[ -z "$odd" ] || { echo "pack: these must not ship, remove them first:"; echo "$odd"; exit 1; }
here=$(pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p dist
for d in skills/*/; do
    name=$(basename "$d")
    cp -R "skills/$name" "$work/$name"
    cp LICENSE CREDITS.md "$work/$name/"
    find "$work/$name" \( -name .DS_Store -o -name __pycache__ -o -name '*.pyc' \) -prune -exec rm -rf {} +
    chmod -R u=rwX,go=rX "$work/$name"
    find "$work/$name" -exec touch -d 1980-02-01T00:00:00 {} +
    rm -f "dist/$name.zip"
    (cd "$work" && find "$name" | LC_ALL=C sort | zip -q -X "$here/dist/$name.zip" -@)
    echo "packed $name"
done
