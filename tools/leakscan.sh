#!/bin/sh
# Leak scan for a public skills repo. POSIX sh, find, grep, sed, sort, iconv and Python 3. No packages.
# Usage: sh tools/leakscan.sh [dir]
# Reads every file name and every text file.
# Reads each line twice: as typed, and as a reader sees it (tools/fold.py). So an odd space, an odd hyphen,
# an HTML entity or a coded link target hides nothing.
# Leaves out .git, Python caches and the dist folder at the top.
# Optional: DENYLIST=/private/words.txt (one word or phrase per line, case ignored).
# Optional: ALLOW='a fixed string' (lines holding it pass the private list; one string per line).
# Optional: STRICT=1 (a file it could not read in full makes the scan exit 1).
# A strict scan skips files named .DS_Store and names each one. Git ignores them and no zip holds them.
# It skips Python cache files (__pycache__/*.pyc) the same way. Any other file in such a folder is read.
# The email and phone in credits.json at the scanned root pass: they are the author's public credits.
# Exit codes: 0 clean, 1 something found, 2 the scan could not run or finish.

# A grep that fails finds nothing, and that would read as clean. So try each kind of call first.
# $1 is what is tried, $2 is the exit code. Code 1 only means "no match".
works() {
    [ "$2" -le 1 ] || { echo "leak scan: grep cannot run the $1, so nothing is proved" >&2; exit 2; }
}
printf 'ab12\n' | LC_ALL=C grep -nHEI -e '[a-z]{2}[0-9]+' > /dev/null || works "options this scan needs" 2

if [ -n "${DENYLIST:-}" ]; then
    # A list in UTF-16 or UTF-32 holds zero bytes and can match nothing.
    if [ -f "$DENYLIST" ] && [ -r "$DENYLIST" ] && ! LC_ALL=C tr -d '\000' < "$DENYLIST" | cmp -s - "$DENYLIST"; then
        echo "leak scan: the private word list is not plain text. Save it as UTF-8." >&2
        exit 2
    fi
    # Drop Windows line ends and outer spaces, which match nothing. Drop blank lines, which match everything.
    # The C locale keeps words with bytes that are not UTF-8.
    # Some editors put a byte order mark first. It would hide the first word.
    mark=$(printf '\357\273\277')
    words=$(LC_ALL=C tr -d '\r' < "$DENYLIST" | LC_ALL=C sed "1s/^$mark//; s/^[[:space:]]*//; s/[[:space:]]*\$//" | LC_ALL=C grep -v '^[[:space:]]*$')
    [ -n "$words" ] || { echo "leak scan: DENYLIST is missing or empty: $DENYLIST" >&2; exit 2; }
    if command -v iconv > /dev/null && ! iconv -f UTF-8 -t UTF-8 "$DENYLIST" > /dev/null 2>&1; then
        echo "leak scan: the private word list is not valid UTF-8. Save it as UTF-8 to match every file." >&2
    fi
fi

case $0 in */*) fold=$(CDPATH= cd "${0%/*}" && pwd)/fold.py ;; *) fold=$(pwd)/fold.py ;; esac

dir="${1:-.}"
case $dir in -*) dir="./$dir" ;; esac
CDPATH= cd "$dir" > /dev/null || { echo "leak scan: no such folder: $dir" >&2; exit 2; }
found=0

# Every file to read, bar .git and the built zips. Python's cache is read too.
files() {
    find . \( -path ./.git -o -path ./dist \) -prune -o -type f "$@"
}

# A folder that find cannot enter goes unread, so stop. Later calls to find feed grep, which hides this.
walk() {
    files -print > /dev/null || { echo "leak scan: could not walk every folder, so nothing is proved" >&2; exit 2; }
}
walk

# The lines and names that read differently once odd characters are made plain. A failure here must not read as clean.
folded=$(files -exec python3 -I "$fold" {} +) || {
    echo "leak scan: python3 could not run fold.py on every file, so nothing is proved" >&2; exit 2
}

# Read one value from credits.json (one key per line), escaped for sed.
credit() {
    [ -f credits.json ] || return 0
    sed -n "s/^ *\"$1\": *\"\([^\"]*\)\".*/\1/p" credits.json | sed 's/[][\\.*^$/]/\\&/g'
}
allow_email=$(credit email)
allow_phone=$(credit phone)

# Take a credits value out of a line, but only where it stands alone.
# $1 value, $2 characters that would make it part of something longer
drop() {
    LC_ALL=C sed -e ':a' -e "s/^$1\(\.\{0,1\}\)\$/\1/" -e "s/^$1\(\.\{0,1\}[^$2]\)/\1/" \
        -e "s/\([^$2]\)$1\(\.\{0,1\}\)\$/\1\2/" -e "s/\([^$2]\)$1\(\.\{0,1\}[^$2]\)/\1\2/" -e 'ta'
}

# Drop the credits values from each hit, then keep the hit only if the pattern still matches.
unallowed() {
    while IFS= read -r line; do
        rest=$line
        [ -n "$allow_email" ] && rest=$(printf '%s\n' "$rest" | drop "$allow_email" 'A-Za-z0-9._%+-')
        [ -n "$allow_phone" ] && rest=$(printf '%s\n' "$rest" | drop "$allow_phone" '0-9')
        printf '%s\n' "$rest" | LC_ALL=C grep -qE -e "$1" && printf '%s\n' "$line"
    done
    return 0
}

scan() {
    # $1 label, $2 extended regex
    printf 'x\n' | LC_ALL=C grep -E -e "$2" > /dev/null
    works "pattern for: $1" "$?"
    out=$( {
        files -exec env LC_ALL=C grep -nHEI -e "$2" {} +
        { files -print | grep -IE -e "$2"; files -print | LC_ALL=C grep -E -e "$2"; } | LC_ALL=C sort -u
        printf '%s\n' "$folded" | LC_ALL=C grep -aE -e "$2"
    } | unallowed "$2")
    if [ -n "$out" ]; then
        printf '%s\n%s\n\n' "FOUND: $1" "$out"
        found=1
    fi
}

scan "mail address" '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
scan "phone number" '(\+[0-9]{1,3}[ -]?)?[0-9]{5}[ -]?[0-9]{5}|\+[0-9]([ .()-]*[0-9]){7,14}|([0-9]{3}[ .-]|[0-9]{3}\)[ .-]?)[0-9]{3}[ .-][0-9]{4}|(^|[^0-9])\(?0[0-9]{2,4}\)?[ -][0-9]{3,4}[ -][0-9]{3,4}|(wa\.me/|[?&]phone=|(^|[^A-Za-z])(tel|sms):)\+?[0-9]([ .()-]{0,2}[0-9]){7,14}'
scan "card or ID number" '[0-9]{4}[ -][0-9]{4}[ -][0-9]{4}|(^|[^A-Za-z0-9])[A-Z]{5}[0-9]{4}[A-Z]([^A-Za-z0-9]|$)|(^|[^A-Za-z0-9-])[0-9]{3}-[0-9]{2}-[0-9]{4}([^A-Za-z0-9-]|$)'
scan "long id or token" '[A-Za-z0-9_-]{28,}'
scan "key or password" '(AKIA|ASIA)[0-9A-Z]{16}|(^|[^A-Za-z0-9])(sk|pk|rk|gh[pousr]|glpat|whsec)[-_][A-Za-z0-9_-]{16,}|hooks\.slack\.com/services/|(PASSWORD|SECRET|TOKEN|API_KEY)=[^[:space:]"$<]{8,}|xox[a-z]-[A-Za-z0-9-]{8,}|BEGIN [A-Z ]*PRIVATE KEY|eyJ[A-Za-z0-9_-]{6,}\.eyJ|([Pp]assword|PASSWORD|[Ss]ecret|SECRET|[Tt]oken|TOKEN|[Aa][Pp][Ii][_-]?[Kk][Ee][Yy])["'\'']?[[:space:]]*[:=][[:space:]]*["'\''][^"'\'' ]{8,}'
scan "uuid" '[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}'
scan "private link" '(docs|drive|sheets)\.google\.com/[^ )]*/d/[A-Za-z0-9_-]{10,}|/folders/[A-Za-z0-9_-]{10,}|claude\.ai/(artifact|chat|code|project|share|public)/|trig_[A-Za-z0-9]+|dropbox\.com/(s|sh|scl)/'
scan "private path" '/(home|Users)/[A-Za-z0-9._-]+/|[A-Za-z]:[\\/]+Users[\\/]|/root[/]'

if [ -n "${DENYLIST:-}" ]; then
    printf 'x\n' | grep -iwF -e "$words" > /dev/null
    works "private word list" "$?"
    # Your locale matches accents in either case. The C locale reads lines that are not UTF-8.
    out=$( {
        files -exec grep -nHIiwF -e "$words" {} +
        files -print | grep -IiwF -e "$words"
        files -exec env LC_ALL=C grep -nHIiwF -e "$words" {} +
        files -print | LC_ALL=C grep -iwF -e "$words"
        printf '%s\n' "$folded" | LC_ALL=C grep -aiwF -e "$words"
    } | LC_ALL=C sort -u)
    # A blank line would match every hit, so blank lines go here too.
    pass=$(printf '%s\n' "${ALLOW:-}" | grep -v '^[[:space:]]*$')
    if [ -n "$pass" ]; then out=$(printf '%s\n' "$out" | LC_ALL=C grep -vF -e "$pass"); fi
    if [ -n "$out" ]; then
        printf '%s\n%s\n\n' "FOUND: word from your private list" "$out"
        found=1
    fi
fi

# grep skips binary files. Name them, so that nobody takes them for scanned.
skipped=$(files -exec sh -c 'for f; do tr -d "\000" < "$f" | cmp -s - "$f" || printf "%s\n" "$f"; done' sh {} +)
# Finder leaves .DS_Store files. Tests check that git ignores them and that no zip holds one.
if [ "${STRICT:-}" = 1 ]; then
    printf '%s\n' "$skipped" | LC_ALL=C sed -n '/\/\.DS_Store$/s/^/SKIPPED (Finder file, never shipped): /p'
    printf '%s\n' "$skipped" | LC_ALL=C sed -n '/\/__pycache__\/[^/]*\.pyc$/s/^/SKIPPED (Python cache, never shipped): /p'
    skipped=$(printf '%s\n' "$skipped" | LC_ALL=C grep -v -e '/\.DS_Store$' -e '/__pycache__/[^/]*\.pyc$')
fi
if [ -n "$skipped" ] && [ "${STRICT:-}" = 1 ]; then
    printf '%s\n%s\n\n' "FOUND: files the scan could not read in full" "$skipped"
    found=1
elif [ -n "$skipped" ]; then
    printf '%s\n%s\n\n' "NOT READ IN FULL (binary or locked, look at these by hand):" "$skipped"
fi

# Walk again, in case a folder was shut or removed during the scan.
walk

if [ "$found" -eq 0 ]; then
    echo "leak scan: clean"
fi
exit "$found"
