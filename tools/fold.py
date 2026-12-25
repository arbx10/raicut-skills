#!/usr/bin/env python3
"""Show each line of a file as a reader sees it, for tools/leakscan.sh. Standard library only.

It reads entities and link codes, makes odd spaces, hyphens and digits plain, and drops characters that show nothing.
It prints a line, or a file name, only when that changed it. The scan has already read the rest as typed.
Usage: python3 tools/fold.py FILE...
"""
import html
import os
import re
import sys
import unicodedata
from urllib.parse import unquote

SPACES = '\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\x0b\x0c\x85'   # no tab: it parts columns of numbers
GAP = re.compile('[ %s]+' % SPACES)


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
        out.append('-' if kind == 'Pd' or c == '\u2212' else str(unicodedata.digit(c)) if kind == 'Nd' else c)
    return ''.join(out)


def main(paths):
    out = open(1, 'w', encoding='utf-8', errors='surrogateescape', closefd=False)
    for p in paths:
        name = os.fsencode(p).decode('utf-8', 'surrogateescape').replace('\n', ' ')
        if fold(name) != name:
            print(fold(name), file=out)
        try:
            with open(p, 'rb') as f:
                data = f.read()
        except OSError:
            data = b'\0'
        if b'\0' in data:   # not text, or locked. The scan names it
            continue
        # Split on line ends only. Other breaks, such as U+2028, would cut a number in two.
        for n, line in enumerate(data.decode('utf-8', 'surrogateescape').split('\n'), 1):
            if fold(line) != line:
                print('%s:%d:%s' % (name, n, fold(line).replace('\n', ' ')), file=out)
    out.flush()


if __name__ == '__main__':
    main(sys.argv[1:])
