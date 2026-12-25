#!/bin/sh
# Build dist/<name>.zip for every skill. POSIX sh and zip.
# tools/ship.txt lists every file that may ship. A file that is not listed stops the pack, and so does a listed one that is missing.
# Each zip holds the skill folder at the top level, plus the repo's LICENSE and CREDITS.md.
# The same files always give the same bytes: order, times and modes are fixed.
# Usage: sh tools/pack.sh        (run from the repo root)

set -eu
LC_ALL=C; export LC_ALL   # so a-z means plain letters, and any byte in a name can be read
ship=tools/ship.txt
for f in LICENSE CREDITS.md "$ship"; do
    [ -f "$f" ] || { echo "pack: $f is missing at the repo root. LICENSE and CREDITS.md come from python3 tools/credits.py"; exit 1; }
done
# $1 why, $2 the paths. A path may hold screen codes, so odd bytes are shown as question marks.
stop() { echo "pack: $1"; printf '%s\n' "$2" | tr '\001-\011\013-\037\177-\377' '?'; exit 1; }

# A line end in a name would make one path read as two. The second could name a file outside the repo. So this check comes first.
odd=$(find skills -name '*[[:cntrl:]]*')
[ -z "$odd" ] || stop "these names hold a control character:" "$odd"
odd=$(find skills -type l)
[ -z "$odd" ] || stop "these are links, and a pack holds real files only:" "$odd"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# Plain names only, so no line of the list can point outside or at a hidden file.
sed -e '/^#/d' -e '/^$/d' "$ship" | sort > "$work/list"
odd=$(grep -vE '^[A-Za-z0-9][A-Za-z0-9_.-]*(/[A-Za-z0-9][A-Za-z0-9_.-]*)+$' "$work/list") || [ $? -eq 1 ]
[ -z "$odd" ] || stop "these lines in $ship are not plain paths:" "$odd"
odd=$(uniq -d "$work/list")
[ -z "$odd" ] || stop "these lines in $ship are there twice:" "$odd"
# Finder files and Python's own cache may lie in the folder. They are not on the list, so they never ship.
find skills ! -type d ! \( -type f -name .DS_Store \) ! \( -type f -path '*/__pycache__/*.pyc' \) | sed 's|^skills/||' | sort > "$work/there"
odd=$(comm -13 "$work/list" "$work/there")
[ -z "$odd" ] || stop "these files are not in $ship. Remove them from skills/, or add each one that must ship:" "$odd"
odd=$(comm -23 "$work/list" "$work/there")
[ -z "$odd" ] || stop "these files are in $ship but not in skills/:" "$odd"

here=$(pwd)
mkdir -p dist "$work/zip"
while IFS= read -r p; do
    mkdir -p "$work/zip/${p%/*}"
    cp -P "skills/$p" "$work/zip/$p"
done < "$work/list"
odd=$(find "$work/zip" -type l)
[ -z "$odd" ] || stop "these turned into links while the pack ran:" "$odd"
for d in "$work"/zip/*/; do
    name=$(basename "$d")
    cp LICENSE CREDITS.md "$work/zip/$name/"
    chmod -R u=rwX,go=rX "$work/zip/$name"
    find "$work/zip/$name" -exec touch -d 1980-02-01T00:00:00 {} +
    rm -f "dist/$name.zip"
    (cd "$work/zip" && find "$name" | sort | zip -q -X "$here/dist/$name.zip" -@)
    echo "packed $name"
done
