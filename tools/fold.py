#!/usr/bin/env python3
"""Show each line of a file as a reader sees it, for tools/leakscan.sh. Standard library only.

It reads entities and link codes, makes odd spaces, hyphens and digits plain, and drops characters that show nothing.
It prints a line, or a file name, only when that changed it. The scan has already read the rest as typed.
It also prints each hidden mail address, closed up. A gap, a tag, a line end or plain words can hide one.
A tag or a line end can part a password word from its value. It prints the two together.
It marks an id of 20 to 27 characters with "short id: ". The scan has its own pattern for longer ones.
It never follows a link. It prints the name of the link and where it points.
With --words it prints each line or name that holds a private word. WORDS and ALLOW hold one entry on each line.
Python matches the words, not grep, so letter case works in every locale.
Usage: python3 tools/fold.py [--words] FILE...
"""
import html
import os
import re
import sys
import unicodedata
from urllib.parse import unquote

SPACES = '\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\x0b\x0c\x85'   # no tab: it parts columns of numbers
GAP = re.compile('[ %s]+' % SPACES)

# Each length has a limit, so one very long line cannot stall the scan.
MAIL = re.compile(r'[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,255}\.[A-Za-z]{2,}')
# A gap makes an address look like prose or code. So its last part must be a known one.
# File endings that are also places, such as md and py, stay out.
ENDS = ('com org net edu gov mil int info biz name pro app dev xyz site online store shop tech cloud email agency studio design '
        'world live global digital space blog news group team work life law bank health care example test invalid '
        'in uk ca sg us eu au nz ie de fr es it nl be at ch se no dk fi pl pt gr cz hu ro io ai co me tv ae hk jp cn kr my ph id '
        'th vn br mx za ng ke il tr sa qa lk bd np pk').split()
END = '(?:%s)(?![A-Za-z0-9_-])' % '|'.join(f(e) for e in ENDS for f in (str.lower, str.upper))
ANY_END = END.replace('(?:', '(?:%s|' % '|'.join(e.title() for e in ENDS), 1)
PART = '[A-Za-z0-9-]{1,63}'
USER = '[A-Za-z0-9._%+-]{1,64}'
GAPS = (
    # Gaps round the sign or a dot. After a dot and a gap, a capital starts a new sentence.
    # So there the last part counts only in all lower case or all capitals.
    re.compile(r'(%s ?@ ?(?:%s ?\. ?){0,3}%s(?: ?\.%s| ?\. %s))' % (USER, PART, PART, ANY_END, END)),
    re.compile(r'(%s@%s %s(?:\.%s){0,3}\.%s)' % (USER, PART, PART, PART, END)),   # one gap inside the domain
)
WORDS_AT = re.compile(r'(?i)(%s)( |[-_])at\2(?!(?:the|a|an|this|that|each|every|any)\2)(%s(?:(?:\.|\2dot\2)%s){0,3}?)\2dot\2(%s)'
                      % (USER.replace('{1,64}', '{0,63}[A-Za-z0-9]'), *[PART.replace('}', '}?')] * 2, END))
PASS = re.compile('(?i)pass(?:word|wd|phrase)|pwd')
RUN = re.compile(r'(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{20,27}(?![A-Za-z0-9_-])')


def fold(line):
    if line.isascii() and not re.search(r'[&%\\<\x0b\x0c]', line):
        return line
    s = html.unescape(html.unescape(line))
    s = re.sub(r'(?i)<wbr */?>|\\(?=[-+@_()])', '', s)   # Markdown may put a backslash before a sign
    s = unquote(unquote(s))
    s = GAP.sub(lambda m: ' ' if m.group().strip(' ') else m.group(), s)   # plain spaces stay as typed
    out = []
    for c in unicodedata.normalize('NFKC', s):
        kind = unicodedata.category(c)
        if kind == 'Cf' or '\ufe00' <= c <= '\ufe0f' or c == '\u034f':
            continue
        if c == '\u2019':   # a curly apostrophe, as in a street name
            c = "'"
        out.append('-' if kind == 'Pd' or c == '\u2212' else str(unicodedata.digit(c)) if kind == 'Nd' else c)
    return ''.join(out)


def bare(line):
    """The line with no tags, no Markdown marks, and single plain spaces. Signs in brackets, such as [at], are signs."""
    s = ' '.join(fold(line).split())
    s = re.sub(r'(?i) ?[\[({<] ?(?:at|@) ?[\])}>] ?', '@', s)
    s = re.sub(r'@ ?\| ?', '@', s)   # an address split over two table cells
    s = re.sub(r'(?i) ?[\[({<] ?(?:dot|\.) ?[\])}>] ?', '.', s)
    return ' '.join(re.sub(r'<!--.{0,500}?-->|</?[A-Za-z][^<>]{0,2000}>|[*`]', '', s).split())


def passwords(rows):
    """Each password word with its value, where a tag or line end parts them."""
    for i, row in enumerate(rows):
        if not PASS.search(row):
            continue
        text = fold(row)
        flat = ' '.join(re.sub('<[^<>]{1,2000}>', ' ', re.sub('(?i)</t[dh]>', ' | ', text)).split())
        if flat != ' '.join(text.split()) and PASS.search(flat):
            yield i + 1, flat
        if re.search('[:=][\\s"\'`*]*$', flat):
            after = next((x.split() for x in rows[i + 1:i + 6] if x.strip()), [])
            if len(after) == 1:   # more than one word is prose
                yield i + 1, flat + ' ' + fold(after[0])


def hidden(s, seen):
    """The mail addresses in s once the gaps are closed. Those that can be read in seen stay out."""
    seen = set(MAIL.findall(seen))   # one search, as a line can hold thousands
    if re.search('(?i)[ _-]dot[ _-]', s):
        s = WORDS_AT.sub(lambda m: '%s@%s.%s' % (m.group(1), re.sub(r'(?i)[ _-]dot[ _-]', '.', m.group(3)), m.group(4)), s)
    out = {}
    for at in re.finditer('@', s):
        near, old = s[max(0, at.start() - 66):at.start() + 300], None
        first, last = at.start() <= 66, at.start() + 300 >= len(s)
        while near != old:
            old = near
            near = re.sub(r'(?i)(@[A-Za-z0-9.-]{1,99}) dot (?=(?:%s dot ){0,3}%s)' % (PART, END), r'\1.', near)
        for gap in GAPS:
            near = gap.sub(lambda m: m.group().replace(' ', ''), near)
        # An address that touches a cut end is only a part of one. Its own sign has a window too.
        for m in MAIL.finditer(near):
            if m.group() not in seen and (first or m.start()) and (last or m.end() < len(near)):
                out[m.group()] = 1
    return list(out)


def split(rows):
    """Each address cut by a line end, with the line number of its start. Blank lines between do not count."""
    rows = [x.split() for x in rows]
    for i, row in enumerate(rows):
        if not row:
            continue
        after = []
        for more in rows[i + 1:i + 6]:
            while more and not more[0].strip('>#/|+-'):   # a quote or comment mark
                more = more[1:]
            after += more[:4]
            if len(after) >= 4:
                break
        text = ' '.join(row[-4:] + after)
        alone = hidden(' '.join(row), '') + hidden(' '.join(after), '')
        for m in hidden(text, text):
            if not any(m in x or x in m for x in alone):
                yield i + 1, m


def short_ids(s):
    """Runs that look made by a machine. Slugs, dates and names in code pass."""
    for run in RUN.findall(s):
        mixed = [x for x in re.split('[-_]', run) if re.search('[0-9]', x) and re.search('[A-Za-z]', x)]
        cases = re.search('[a-z]', run) and re.search('[A-Z]', run)
        # Two long mixed parts are an id. Two short ones, as in "utf8-to-utf16", are names.
        if mixed and (cases or not re.search('[-_]', run) or sum(len(x) > 5 for x in mixed) > 1):
            yield run


def named(p):
    """The file name as text. A link also shows where it points."""
    name = os.fsencode(p)
    if os.path.islink(p):
        name += b' -> ' + os.fsencode(os.readlink(p))
    return name.decode('utf-8', 'surrogateescape').replace('\n', ' ')


def lines(p):
    """The lines of a text file. Gives an empty list for a link, a locked file or a binary file. The scan names those."""
    if os.path.islink(p):
        return []
    try:
        with open(p, 'rb') as f:
            data = f.read()
    except OSError:
        return []
    if b'\0' in data:
        return []
    # Split on line ends only. Other breaks, such as U+2028, would cut a number in two.
    return data.decode('utf-8', 'surrogateescape').split('\n')


def low(s):
    """The text with letter case taken out. The second list holds each character's place in s."""
    out, at = [], []
    for i, c in enumerate(s):
        for d in c.casefold():
            out.append(d)
            at.append(i)
    return ''.join(out), at


def entries(key):
    """Each line of a setting, as typed and as a reader sees it. Blank lines go, as they would match everything."""
    text = os.fsencode(os.environ.get(key, '')).decode('utf-8', 'surrogateescape')
    rows = [x.rstrip('\r') for x in text.split('\n') if x.strip()]
    return sorted(x for x in {f(x) for x in rows for f in (lambda t: unicodedata.normalize('NFC', t), fold)} if x.strip())


def finder(words, allow):
    """A test for one line. A private word passes only where it lies inside an allowed text."""
    # Only plain letters, digits and _ make a longer word. So an odd byte beside a word never hides it.
    rules = []
    for w in words:
        parts = low(w)[0].split()
        rules.append((parts[0], re.compile(r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])' % r'\s+'.join(re.escape(x) for x in parts))))

    def holds(line):
        line = unicodedata.normalize('NFC', line)
        text, at = low(line)
        hits = [(at[m.start()], at[m.end() - 1] + 1) for first, r in rules if first in text for m in r.finditer(text)]
        if not hits:
            return False
        safe = [(m.start(), m.start() + len(a)) for a in allow for m in re.finditer('(?=%s)' % re.escape(a), line)]
        return any(not any(a <= start and end <= b for a, b in safe) for start, end in hits)
    return holds


def private(paths, out):
    words = entries('WORDS')
    if not words:
        sys.exit('fold: the private word list holds no word')   # an empty list would read as clean
    holds = finder(words, entries('ALLOW'))
    for p in paths:
        name = named(p)
        if holds(name) or holds(fold(name)):
            print(name, file=out)
        for n, line in enumerate(lines(p), 1):
            for seen in (line, fold(line)):
                if holds(seen):
                    print('%s:%d:%s' % (name, n, seen.replace('\n', ' ')), file=out)
                    break


def main(args):
    out = open(1, 'w', encoding='utf-8', errors='surrogateescape', closefd=False)
    if args[:1] == ['--words']:
        private(args[1:], out)
        out.flush()
        return
    for p in args:
        name, rows = named(p), lines(p)
        if os.path.islink(p):
            print(name, file=out)
        flat = [bare(x) for x in rows]
        for where, line, plain in [(name, name, bare(name))] + [('%s:%d' % (name, n), *x) for n, x in enumerate(zip(rows, flat), 1)]:
            seen = fold(line)
            if seen != line:
                print(seen if where is name else '%s:%s' % (where, seen.replace('\n', ' ')), file=out)
            for m in hidden(plain, seen):
                print('%s:%s' % (where, m), file=out)
            for run in short_ids(seen):
                print('short id: %s:%s' % (where, run), file=out)
        for n, m in passwords(rows):
            print('%s:%d:%s' % (name, n, m.replace('\n', ' ')), file=out)
        for n, m in split(flat):
            print('%s:%d:%s' % (name, n, m), file=out)
    out.flush()


if __name__ == '__main__':
    main(sys.argv[1:])
