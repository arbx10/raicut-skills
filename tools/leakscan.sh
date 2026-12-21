#!/bin/sh
# Leak scan for a public skills repo. POSIX sh, grep only. No dependencies.
# Usage: sh tools/leakscan.sh [dir]
# Optional: DENYLIST=/private/words.txt (one word or phrase per line, case ignored).
# Optional: ALLOW='a fixed string' (lines holding it pass the private list).
# The email and phone in credits.json at the scanned root pass: they are the author's public credits.
# Exit 0 when clean, 1 when anything is found.

dir="${1:-.}"
found=0

# Read one value from credits.json (one key per line), escaped for sed.
credit() {
    [ -f "$dir/credits.json" ] || return 0
    sed -n "s/^ *\"$1\": *\"\([^\"]*\)\".*/\1/p" "$dir/credits.json" | sed 's/[][\\.*^$/]/\\&/g'
}
allow_email=$(credit email)
allow_phone=$(credit phone)

# Drop the credits values from each hit, then keep the hit only if the pattern still matches.
unallowed() {
    while IFS= read -r line; do
        rest=$line
        [ -n "$allow_email" ] && rest=$(printf '%s\n' "$rest" | sed "s/$allow_email//g")
        [ -n "$allow_phone" ] && rest=$(printf '%s\n' "$rest" | sed "s/$allow_phone//g")
        printf '%s\n' "$rest" | grep -qE -e "$1" && printf '%s\n' "$line"
    done
    return 0
}

scan() {
    # $1 label, $2 extended regex
    out=$(grep -rnEI --exclude-dir=.git --exclude-dir=dist --exclude=leakscan.sh -e "$2" "$dir" 2>/dev/null | unallowed "$2")
    if [ -n "$out" ]; then
        printf '%s\n%s\n\n' "FOUND: $1" "$out"
        found=1
    fi
}

scan "mail address" '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
scan "phone number" '(\+[0-9]{1,3}[ -]?)?[0-9]{5}[ -]?[0-9]{5}'
scan "long id or token" '[A-Za-z0-9_-]{28,}'
scan "uuid" '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
scan "private link" '(docs|drive|sheets)\.google\.com/[^ )]*/d/[A-Za-z0-9_-]{10,}|/folders/[A-Za-z0-9_-]{10,}|claude\.ai/(artifact|chat)/|trig_[A-Za-z0-9]+'

if [ -n "${DENYLIST:-}" ] && [ -f "$DENYLIST" ]; then
    out=$(grep -rnIiwF --exclude-dir=.git --exclude-dir=dist -f "$DENYLIST" "$dir" 2>/dev/null)
    # ALLOW: one fixed string, such as the licence holder line, that may match the list
    if [ -n "${ALLOW:-}" ]; then out=$(printf '%s\n' "$out" | grep -vF -- "$ALLOW"); fi
    if [ -n "$out" ]; then
        printf '%s\n%s\n\n' "FOUND: word from your private list" "$out"
        found=1
    fi
fi

if [ "$found" -eq 0 ]; then
    echo "leak scan: clean"
fi
exit "$found"
