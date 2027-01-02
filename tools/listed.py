#!/usr/bin/env python3
"""Stop when a listing names a skill that is not in skills/. Standard library only. tools/release.sh runs it.

A plugin whose skill folder has gone does not fail in Claude Code. It loads every other skill instead.
It reads .claude-plugin/marketplace.json and the README.
In the README it reads skill paths, zip paths and install lines.
Usage: python3 tools/listed.py        (run from the repo root)
"""
import json
import os
import re
import sys
from collections import Counter

MARKET = '.claude-plugin/marketplace.json'


# Options of "plugin install" that take a value of their own.
VALUED = ('-s', '--scope', '--marketplace', '--config')


def installs(readme):
    """The words after each "plugin install", wherever it stands in a line."""
    return [m.split() for m in re.findall(r'(?:/|\bclaude )plugin install[ \t]+([^\n`|&;#<]+)', readme)]


def option(words, name):
    """The value of one option, or nothing."""
    for i, w in enumerate(words):
        if w == name:
            return ''.join(words[i + 1:i + 2])
        if w.startswith(name + '='):
            return w[len(name) + 1:]
    return ''


def target(words):
    """The plugin that an install line names, past any option."""
    skip = False
    for w in words:
        if skip or w.startswith('-'):
            skip = not skip and w in VALUED
            continue
        return w
    return ''


def paths(readme, own):
    """Each path under skills/ or dist/ of this repo. A link to another repo is no listing."""
    for word in re.findall(r'[^\s()<>"\'`\[\]|]+', readme):
        word = word.rstrip('.,;:!?')
        web = re.match(r'https?://(?:www\.)?(?:github\.com/([^/]+/[^/]+)/(?:tree|blob|raw)|raw\.githubusercontent\.com/([^/]+/[^/]+))/[^/]+/(.*)', word)
        if web:
            if (web.group(1) or web.group(2)).lower() != own:
                continue
            path = web.group(3)
        else:
            path = re.sub(r'^\.?/', '', word)
        m = re.match(r'(skills|dist)/([^/#?*{}$]+)', path)
        if m:
            yield word, m.group(2) if m.group(1) == 'skills' else m.group(2).rsplit('.', 1)[0]


def main():
    # Names come from the folder list, so letter case counts on every disk.
    there = {n for n in os.listdir('skills') if os.path.isfile(os.path.join('skills', n, 'SKILL.md'))}
    bad, plugins = [], set()
    with open(MARKET, encoding='utf-8') as f:
        market = json.load(f)
    for p in market['plugins']:
        plugins.add(p['name'])
        source = p.get('source', './')
        if not isinstance(source, str) or os.path.normpath(source) != '.':
            continue   # its skills live in another place
        listed = p.get('skills')
        if not isinstance(listed, list) or not listed:
            bad.append('PLUGIN LISTS NO SKILL: %s in %s' % (p['name'], MARKET))
            continue
        for path in listed:
            m = re.fullmatch(r'\./skills/([^/]+)/?', str(path))
            if not m or m.group(1) not in there:
                bad.append('LISTED, BUT NO SUCH SKILL: %s in %s' % (path, MARKET))
    with open('README.md', encoding='utf-8') as f:
        readme = f.read()
    lines = installs(readme)
    # The repo that most install lines name is this one.
    repos = Counter(filter(None, (option(x, '--marketplace').lower() for x in lines)))
    own = repos.most_common(1)[0][0] if repos else ''
    # A new skill has no zip yet. So a zip link counts when its skill is there.
    for word, name in paths(readme, own):
        if name not in there:
            bad.append('LISTED, BUT NO SUCH SKILL: %s in README.md' % word)
    for words in lines:
        name, _, place = target(words).partition('@')
        place = place or option(words, '--marketplace').lower()
        if name and place in ('', own, market['name']) and name not in plugins:
            bad.append('INSTALL LINE FOR NO PLUGIN: %s in README.md' % name)
    print('\n'.join(ascii(line)[1:-1] for line in bad), end='\n' if bad else '')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
