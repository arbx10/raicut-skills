#!/bin/sh
# Leak scan for a public skills repo. POSIX sh, find, grep, sed, sort, iconv and Python 3. No packages.
# Usage: sh tools/leakscan.sh [dir]
# Reads every file name and every text file.
# Reads each line twice: as typed, and as a reader sees it (tools/fold.py). So an odd space, an odd hyphen,
# an HTML entity or a coded link target hides nothing. Nor does a gap, a tag or a line end inside a mail address.
# Leaves out .git, Python caches and the dist folder at the top.
# Optional: DENYLIST=/private/words.txt (one word or phrase per line, case ignored).
# Optional: ALLOW='a fixed string' (a private word passes only inside it). One string per line. Case counts.
# Optional: STRICT=1 (exit 1 on a link, or on a file not read in full).
# It never follows a link. It reads the name of the link and where it points.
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

# The same files, and links too. A link has no text of its own. Its name and its target can still leak.
both() {
    find . \( -path ./.git -o -path ./dist \) -prune -o \( -type f -o -type l \) "$@"
}

# The lines and names that read differently once odd characters are made plain. A failure here must not read as clean.
folded=$(both -exec python3 -I "$fold" {} +) || {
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

# A workflow line that runs an action, up to the @.
pin='\./\.github/workflows/[A-Za-z0-9._-]*\.ya\{0,1\}ml:[0-9]*:[ -]*uses: *[A-Za-z0-9._-]*/[A-Za-z0-9._/-]*'

# Drop the credits values from each hit, then keep the hit only if the pattern still matches.
# $1 pattern, $2 a sed script that takes out text known to be harmless
unallowed() {
    while IFS= read -r line; do
        rest=$line
        # A workflow pins each action to a commit, and that id is public.
        case $line in ./.github/workflows/*)
            rest=$(printf '%s\n' "$line" | LC_ALL=C sed "s|^$pin@[0-9a-f]\{40\}\$|pinned|; s|^$pin@[0-9a-f]\{40\}[[:space:]]|pinned |") ;;
        esac
        [ -n "$allow_email" ] && rest=$(printf '%s\n' "$rest" | drop "$allow_email" 'A-Za-z0-9._%+-')
        [ -n "$allow_phone" ] && rest=$(printf '%s\n' "$rest" | drop "$allow_phone" '0-9')
        [ -n "${2:-}" ] && rest=$(printf '%s\n' "$rest" | LC_ALL=C sed -E "$2")
        printf '%s\n' "$rest" | LC_ALL=C grep -qE$nocase -e "$1" && printf '%s\n' "$line"
    done
    return 0
}

# Set this to i for a scan that takes any letter case.
nocase=''

# Every line and name that holds a pattern. $1 pattern, $2 sed script for harmless text
rows() {
    {
        files -exec env LC_ALL=C grep -nHEI$nocase -e "$1" {} +
        { files -print | grep -IE$nocase -e "$1"; files -print | LC_ALL=C grep -E$nocase -e "$1"; } | LC_ALL=C sort -u
        printf '%s\n' "$folded" | LC_ALL=C grep -aE$nocase -e "$1"
    } | unallowed "$1" "${2:-}"
}

scan() {
    # $1 label, $2 extended regex or nothing, $3 rows found another way
    # $4 a looser regex, $5 a sed script for its known false alarms
    for p in "${2:-$4}" "${4:-$2}"; do
        printf 'x\n' | LC_ALL=C grep -E$nocase -e "$p" > /dev/null
        works "pattern for: $1" "$?"
    done
    # A sed that fails prints nothing, and that would read as clean.
    [ "$(printf 'x\n' | LC_ALL=C sed -E "${5:-}")" = x ] || {
        echo "leak scan: sed cannot run the script for: $1, so nothing is proved" >&2; exit 2
    }
    out=$([ -z "$2" ] || rows "$2")
    more=$([ -z "${3:-}" ] || printf '%s\n' "$3"; [ -z "${4:-}" ] || rows "$4" "$5")
    # A line that both patterns find shows once.
    [ -z "$more" ] || out=$(printf '%s\n%s\n' "$out" "$more" | LC_ALL=C grep . | LC_ALL=C sort -u)
    if [ -n "$out" ]; then
        printf '%s\n%s\n\n' "FOUND: $1" "$out"
        found=1
    fi
}

scan "mail address" '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'

# The edges of a number or a code that stands alone.
a='(^|[^A-Za-z0-9])'
z='([^A-Za-z0-9]|$)'

# An Indian mobile with other gaps, then eight digits alone. Years pass. So do two halves that both end in 0, such as a screen size.
indian='(^|[^0-9])[6-9][0-9]{4}[ .-]{1,3}[0-9]{5}([^0-9]|$)|(^|[^0-9])[6-9][0-9]{3}[ .-][0-9]{3}[ .-][0-9]{3}([^0-9]|$)'
eight="(^|[^A-Za-z0-9.#]|[^0-9]\.)(([3-9][0-9]|2[1-9])[0-9][1-9][ -]?[0-9]{4}|([3-9][0-9]|2[1-9])[0-9]{2}[ -]?[0-9]{3}[1-9])$z"
# A date typed day first, and an amount, are no phone number.
money=$(printf '[$]|\302\243|\342\202\254|\342\202\271')
day='(0[1-9]|[12][0-9]|3[01])(0[1-9]|1[0-2])(19|20)[0-9]{2}'
harmless="s~(^|[^A-Za-z0-9+])$day($z)~\1date\5~g; s~($money)[0-9]{8}($z)~\1\2~g"
scan "phone number" '(\+[0-9]{1,3}[ -]?)?[0-9]{5}[ -]?[0-9]{5}|\+[0-9]([ .()-]*[0-9]){7,14}|([0-9]{3}[ .-]|[0-9]{3}\)[ .-]?)[0-9]{3}[ .-][0-9]{4}|(^|[^0-9])\(?0[0-9]{2,4}\)?[ -][0-9]{3,4}[ -][0-9]{3,4}|(wa\.me/|[?&]phone=|(^|[^A-Za-z])(tel|sms):)\+?[0-9]([ .()-]{0,2}[0-9]){7,14}'"|$indian" '' "$eight" "$harmless"

# A PAN in any letter case, and a Singapore NRIC or FIN.
# A UK National Insurance number, and a UK driving licence.
pan="$a[A-Za-z]{3}[ABCEFGHJKLPTabcefghjklpt][A-Za-z][0-9]{4}[A-Za-z]$z"
# In lower case with gaps, the first two letters must be valid ones. So "to 12 34 56 a" passes.
low='[abceghj-prstw-z][abceghj-nprstw-z]'
uk="$a$low( [0-9]{2}){3} [a-d]$z|$a$low(-[0-9]{2}){3}-[a-d]$z|$a[A-Z]{2}[ -]?[0-9]{2}[ -]?[0-9]{2}[ -]?[0-9]{2}[ -]?[A-D]$z|$a[A-Za-z]{2}[0-9]{6}[A-Da-d]$z|$a[A-Z9]{5}[0-9]{6}[A-Z9]{2}[0-9][A-Z]{2}$z"
sg="$a[STFGM][ -]?[0-9]{7}[ -]?[A-Z]$z|$a[STFGMstfgm][0-9]{7}[A-Za-z]$z"
scan "card or ID number" '[0-9]{4}[ -][0-9]{4}[ -][0-9]{4}|(^|[^A-Za-z0-9])[A-Z]{5}[0-9]{4}[A-Z]([^A-Za-z0-9]|$)|(^|[^A-Za-z0-9-])[0-9]{3}-[0-9]{2}-[0-9]{4}([^A-Za-z0-9-]|$)'"|$pan|$uk|$sg"

scan "long id or token" '[A-Za-z0-9_-]{28,}' \
    "$(printf '%s\n' "$folded" | LC_ALL=C sed -n 's/^short id: //p' | unallowed '[A-Za-z0-9_-]{20,}')"

# A password with no quotes, after =, a colon, a table bar or "is". docs/TWO-BUILDS.md gives each length.
# A password needs fewer characters than a token, as people choose it.
pass='([Pp][Aa][Ss][Ss]([Ww][Oo][Rr][Dd]|[Ww][Dd]|[Pp][Hh][Rr][Aa][Ss][Ee])|[Pp][Ww][Dd])'
tok='[Tt][Oo][Kk][Ee][Nn]'
word="($pass|[Ss][Ee][Cc][Rr][Ee][Tt]|$tok|[Aa][Pp][Ii][_-]?[Kk][Ee][Yy])"
q='[[:space:]"'\''`*]*'
sep="($q[|:=]+>?$q|[[:space:]][Ii][Ss][[:space:]]+$q)"
v='[^][:space:]"'\''`<>()}{$,;|[]'   # a value may start with this. Brackets and $ mean code
# Keep the braces this way round. An open and a closed brace side by side make find stop.
w='[^][:space:]"'\''`<>()}{[]'
end='([][:space:]"'\''`<,;&)|]|$)'
# A value with a digit in any place: six characters or more, then seven or more.
six="([0-9]$w{5,}|$v[0-9]$w{4,}|$v$w[0-9]$w{3,}|$v$w{2}[0-9]$w{2,}|$v$w{3}[0-9]$w|$v$w{4,}[0-9])"
seven="([0-9]$w{6,}|$v[0-9]$w{5,}|$v$w[0-9]$w{4,}|$v$w{2}[0-9]$w{3,}|$v$w{3}[0-9]$w{2,}|$v$w{4}[0-9]$w|$v$w{5,}[0-9])"
loose="$pass$sep$six|$word$sep$seven|$pass=[\"'\`]?$v{5,}$end|$word=$v{8,}$end|$pass$sep$v{12,}[[:space:]]*\$"
# Names in code pass for each word. Design tokens pass for "token" alone: a colour, a date, a number, a size or a plain slug.
code='(self|this|config|settings|process\.env|os\.environ|import\.meta\.env)(\.[A-Za-z_][A-Za-z0-9_]*)+'
design='#[0-9A-Fa-f]{3,8}|[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]+|([0-9]+(px|rem|em|pt))+|[a-z]+(-([a-z]+|[0-9]{1,4}[a-z]{0,2}))+'
names="s~($word$sep)$code$end~\\1\$\\8~g; s~($tok$sep)($design)$end~\\1\$\\8~g"
scan "key or password" '(AKIA|ASIA)[0-9A-Z]{16}|(^|[^A-Za-z0-9])(sk|pk|rk|gh[pousr]|glpat|whsec)[-_][A-Za-z0-9_-]{16,}|hooks\.slack\.com/services/|(PASSWORD|SECRET|TOKEN|API_KEY)=[^[:space:]"$<]{8,}|xox[a-z]-[A-Za-z0-9-]{8,}|BEGIN [A-Z ]*PRIVATE KEY|eyJ[A-Za-z0-9_-]{6,}\.eyJ|([Pp]assword|PASSWORD|[Ss]ecret|SECRET|[Tt]oken|TOKEN|[Aa][Pp][Ii][_-]?[Kk][Ee][Yy])["'\'']?[[:space:]]*[:=][[:space:]]*["'\''][^"'\'' ]{8,}' '' "$loose" "$names"
scan "uuid" '[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}'
# A host counts in any letter case. Public pages on notion.com pass.
site='help|blog|product|products|templates|pricing|customers|integrations|releases|careers|about|security|enterprise|teams|use-case|webinars|community|startups|education|guides|legal|docs|download|desktop|mobile'
public="s~notion\.com/([a-z]{2}(-[a-z]{2})?/)?($site)([^A-Za-z0-9_-]|\$)~notion\4~g"
nocase=i
scan "private link" '(docs|drive|sheets)\.google\.com/[^ )]*/d/[A-Za-z0-9_-]{10,}|/folders/[A-Za-z0-9_-]{10,}|claude\.ai/(artifact|chat|code|project|share|public)/|dropbox\.com/(s|sh|scl)/|notion\.(so|site)/[^ )]|app\.notion\.com/|(^|[^A-Za-z0-9-])box\.com/(s|v|f|file|folder|notes|shared|embed)/|1drv\.ms/|onedrive\.(live\.)?com/[^ )]|docs\.live\.net/|sharepoint\.com/|figma\.com/(design|file|proto|board|slides|make|deck)/' \
    '' '(^|[^A-Za-z0-9-])notion\.com/[^ /)]+/[^ )]' "$public"
nocase=''
scan "private link" 'trig_[A-Za-z0-9]+'
scan "private path" '/(home|Users)/[A-Za-z0-9._-]+/|[A-Za-z]:[\\/]+Users[\\/]|/root[/]'

o='\.[0-9]{1,3}'
# A found line starts with its path and line number. That counts as a left edge too.
scan "private network address" "(^|[^0-9.])(10$o|172\.(1[6-9]|2[0-9]|3[01])|192\.168)$o$o([^0-9.]|\.[^0-9]|\.?\$)|(^|[^A-Za-z0-9:]|^\./.*:[0-9]+:)[Ff][CcDd][0-9A-Fa-f]{2}:([0-9A-Fa-f]{0,4}:){1,6}[0-9A-Fa-f]{1,4}"

# A house number, one to three names, then a kind of road.
# A name may hold any byte above 127, so an accent hides nothing. The sets below name what it may not hold.
house='(^|[^A-Za-z0-9.])[0-9]{1,5}([/-][0-9A-Za-z]{1,4}|[A-Za-z])?,? +'
name='([^[:cntrl:] -@[-~][^[:cntrl:] -&(-,/-@[-`{-~-]*|[0-9]{1,3}(st|nd|rd|th))'
road='(St\.?|Rd\.?|Ave\.?|Ln\.?|Dr\.?|Blvd\.?|[Ss]treet|STREET|[Rr]oad|ROAD|[Aa]venue|AVENUE|[Ll]ane|LANE|Drive|Boulevard|Terrace|Crescent|Gardens|Highway|Marg|Nagar)'
# These are common words too, so they count only where the text stops.
short='(Close|Court|Place|Square)([,.;)|<"]|[[:space:]]*$)'
street="$house($name +){1,3}($road$z|$short)|$house[a-z]+ +([Ss]treet|[Rr]oad|[Aa]venue)$z"
# Dashes, bullets and emoji start with these bytes. They are no part of a name.
signs=$(printf '[\342\360]')
# Some phrases that are no address.
phrase="s~$signs~#~g; s~(Google|Shared|External|USB|Hard|Flash|Cloud|Network) Drive~disk~g; s~Lane Highway~road~g
s~Street (food|art|style|view|photography)~\1~g; s~ (open|wrong|right|same|other|busy|empty|quiet|closed) +(street|road|avenue)~ \2~g"
scan "street address" '' '' "$street" "$phrase"

if [ -n "${DENYLIST:-}" ]; then
    # Python does the match, not grep. With no UTF-8 locale, grep takes an accented capital for another letter.
    WORDS=$words; export WORDS
    out=$(both -exec python3 -I "$fold" --words {} +) || {
        echo "leak scan: python3 could not match the private word list on every file, so nothing is proved" >&2; exit 2
    }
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

# Links in dist count too: a pack writes there.
links=$(find . -path ./.git -prune -o -type l -print) || {
    echo "leak scan: could not walk every folder, so nothing is proved" >&2; exit 2
}
if [ -n "$links" ] && [ "${STRICT:-}" = 1 ]; then
    printf '%s\n%s\n\n' "FOUND: links, which the scan does not follow" "$links"
    found=1
elif [ -n "$links" ]; then
    printf '%s\n%s\n\n' "NOT FOLLOWED (links, look at these by hand):" "$links"
fi

# Walk again, in case a folder was shut or removed during the scan.
walk

if [ "$found" -eq 0 ]; then
    echo "leak scan: clean"
fi
exit "$found"
