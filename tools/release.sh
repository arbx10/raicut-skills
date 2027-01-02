#!/bin/sh
# Release check for this repo. POSIX sh, grep, zip and Python 3.
# 1. Every skill has a valid header.  2. Every skill is listed in the README
# and the marketplace file, and each listed skill is there.  3. Leak scan, with STRICT=1.  4. Rebuild dist/<name>.zip with
# tools/pack.sh.  5. Tests, credits and zips included.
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
    cmp -s LICENSE "$d/LICENSE" || { echo "LICENSE FILE MISSING OR CHANGED: $d"; fail=1; }
done

# A listing whose skill has gone would load the other skills in its place.
python3 -I tools/listed.py || { echo "BAD LISTING: see tools/listed.py"; fail=1; }

# A zip whose skill has gone would still ship.
for z in dist/*.zip; do
    [ -f "$z" ] || continue
    [ -d "skills/$(basename "$z" .zip)" ] || { echo "ZIP WITH NO SKILL: $z"; fail=1; }
done

STRICT=1 sh tools/leakscan.sh . || fail=1

# No font may load from Google servers. Self-host it instead.
if grep -rnE 'fonts\.(googleapis|gstatic)\.com' skills; then
    echo "GOOGLE FONT LINK FOUND: self-host the font"
    fail=1
fi

# A private build carries a PRIVATE.md guard file. It must never ship from here, whatever folder it is in.
# A folder that find cannot enter may hold one. That stops the release too.
guard=$(find . -path ./.git -prune -o -name '[Pp][Rr][Ii][Vv][Aa][Tt][Ee].[Mm][Dd]' -print) || {
    echo "PRIVATE BUILD CHECK: could not walk every folder"
    fail=1
}
if [ -n "$guard" ]; then
    printf '%s\n' "$guard" | tr '\001-\011\013-\037\177' '?'
    echo "PRIVATE BUILD FOUND: remove it from this folder before any release"
    fail=1
fi

if [ "$fail" -ne 0 ]; then
    echo "release: stopped, fix the lines above"
    exit 1
fi

# Pack first: one test compares the zips with their sources.
sh tools/pack.sh
python3 -m unittest discover -s tests -q || {
    echo "release: stopped, a test failed. The zips in dist/ were rebuilt."
    echo "To restore the committed zips, run: git checkout -- dist"
    exit 1
}
echo "release: ok, $(ls dist/*.zip | wc -l | tr -d ' ') zips in dist/"
