#!/bin/sh
# Release check for this repo. POSIX sh, grep, zip and Python 3.
# 1. Every skill has a valid header.  2. Every skill is listed in the README
# and the marketplace file.  3. Leak scan.  4. Tests, credits included.
# 5. Rebuild dist/<name>.zip with tools/pack.sh.
# Usage: sh tools/release.sh        (run from the repo root)

set -eu
fail=0

for d in skills/*/; do
    name=$(basename "$d")
    f="$d/SKILL.md"
    [ -f "$f" ] || { echo "MISSING: $f"; fail=1; continue; }
    head -n 1 "$f" | grep -qx -- '---' || { echo "BAD HEADER: $f"; fail=1; }
    grep -qx "name: $name" "$f" || { echo "NAME MISMATCH: $f"; fail=1; }
    grep -q '^description: ' "$f" || { echo "NO DESCRIPTION: $f"; fail=1; }
    grep -q "(skills/$name)" README.md || { echo "NOT IN README: $name"; fail=1; }
    grep -q "\"./skills/$name\"" .claude-plugin/marketplace.json || { echo "NOT IN MARKETPLACE: $name"; fail=1; }
    [ -f "$d/LICENSE" ] || { echo "NO LICENSE FILE: $d"; fail=1; }
done

sh tools/leakscan.sh . || fail=1
python3 -m unittest discover -s tests -q || fail=1

# No font may load from Google servers. Self-host it instead.
if grep -rnE 'fonts\.(googleapis|gstatic)\.com' skills; then
    echo "GOOGLE FONT LINK FOUND: self-host the font"
    fail=1
fi

# A private build carries a PRIVATE.md guard file. It must never ship from here.
if find skills -name PRIVATE.md | grep -q .; then
    echo "PRIVATE BUILD FOUND: remove it from skills/ before any release"
    fail=1
fi

if [ "$fail" -ne 0 ]; then
    echo "release: stopped, fix the lines above"
    exit 1
fi

sh tools/pack.sh
echo "release: ok, $(ls dist/*.zip | wc -l | tr -d ' ') zips in dist/"
