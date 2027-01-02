"""Tests for the release tools. Standard library only. Run: python3 -m unittest discover -s tests

Planted samples are joined from parts here, so the leak scan stays clean on this file.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SCAN = os.path.join(ROOT, 'tools', 'leakscan.sh')
AT = '@'


class LeakScan(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        shutil.copy(os.path.join(ROOT, 'credits.json'), self.dir)

    def put(self, name, text):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(text if isinstance(text, bytes) else text.encode('utf-8'))
        return path

    def scan(self, target=None, **env):
        return subprocess.run(['sh', SCAN, target or self.dir], capture_output=True, text=True, errors='replace',
                              env=dict(os.environ, **env))

    def test_plants_are_found(self):
        plants = [
            'jo' + AT + 'example.org', '98765 ' + '43210', '+1 415 ' + '555 2671', '(415) ' + '555-2671',
            '415-' + '555-2671', '+44 20 79' + '46 0958', '020 79' + '46 0958', '+65 91' + '23 4567',
            '4111 11' + '11 1111 1111', '1234 56' + '78 9012', 'ABCDE' + '1234F', '123-45' + '-6789',
            'sk-' + 'abc123DEF456ghi789', 'AKIA' + 'IOSFODNN7EXAMPLE', 'xoxb-' + '1234-5678-abcd',
            'password = ' + '"hunter2hunter2"', '-----BEGIN RSA ' + 'PRIVATE KEY-----', 'g' * 30,
            '550E8400-' + 'E29B-41D4-A716-446655' + '440000', 'https://claude.ai/' + 'code/abc',
            'https://claude.ai/' + 'artifact/abc', 'https://www.dropbox.com/' + 's/abc/x',
            '(415)' + '555-0123', 'DB_PASSWORD=' + 'hunter2hunter2', 'ASIA' + 'IOSFODNN7EXAMPLE',
            'glpat-' + 'abc123DEF456ghi7', 'https://hooks.slack.com/' + 'services/T0/B0', '/root' + '/notes.md',
            'C:/' + 'Users/jo', '/home/' + 'jo/notes.md', '/Users/' + 'jo/notes.md', 'C:\\' + 'Users\\jo',
        ]
        for text in plants:
            with self.subTest(text):
                self.put('a.md', 'x ' + text + ' y\n')
                self.assertEqual(self.scan().returncode, 1)

    def test_credits_pass_alone(self):
        # A mail address and a phone in credits.json pass when they stand alone. Made-up values stand in here.
        mail, phone = 'jo' + AT + 'example.org', '+1 415 ' + '555 2671'
        self.put('credits.json', json.dumps({'name': 'Jo', 'email': mail, 'phone': phone}, indent=2) + '\n')
        self.put('a.md', '<%s> %s %s.\n%s, %s\n' % (mail, mail, mail, phone, phone))
        self.assertEqual(self.scan().returncode, 0, self.scan().stdout)
        for text in ('x' + mail, mail + '.example.org', phone + '99999'):
            with self.subTest(text):
                self.put('a.md', text + '\n')
                self.assertEqual(self.scan().returncode, 1)

    def test_no_credits_no_pass(self):
        self.put('credits.json', json.dumps({'name': 'Jo', 'email': '', 'phone': ''}, indent=2) + '\n')
        for text in ('jo' + AT + 'example.org', '+1 415 ' + '555 2671'):
            with self.subTest(text):
                self.put('a.md', text + '\n')
                self.assertEqual(self.scan().returncode, 1)

    def test_plain_text_passes(self):
        self.put('a.md', '21 Dec 2026, 2026-12-21, 1080 by 1920, version 1.2.3, INR 2,55,000, WCAG 2.1\n')
        self.assertEqual(self.scan().returncode, 0, self.scan().stdout)

    def hits(self, samples, want):
        """A tilde splits each sample, so the scan stays clean on this file."""
        for text in samples:
            with self.subTest(ascii(text)):
                self.put('a.md', 'x ' + text.replace('~', '') + ' y\n')
                self.assertEqual(self.scan().returncode, want)

    def test_odd_spaces_and_hyphens(self):
        gaps = ('\u00a0', '\u2009', '\u202f', '\u200b', '\u00ad', '\u2028', ' \u00a0 ', '&nbsp;', '&#160;', '&#xA0;', '&amp;nbsp;', '<wbr>')
        self.hits(['987~65%s432~10' % g for g in gaps], 1)
        self.hits(['415~%s555~%s2671' % (h, h) for h in ('\u2010', '\u2011', '\u2013', '\u2212', '\uff0d', '&#8209;', '&#45;')], 1)
        self.hits(('\uff19\uff18\uff17\uff16\uff15~\uff14\uff13\uff12\uff11\uff10', '\u096f\u096e\u096d\u096c\u096b \u096a\u0969\u0968\u0967\u0966'), 1)
        self.hits(('jo&#64;~example.org', 'jo&commat;~example.org', 'jo\u200b~@example.org', 'jo\uff20~example.org'), 1)

    def test_link_targets_are_read(self):
        self.hits(('[a](tel:%2B1415~5552671)', '[a](tel:9123-~4567)', '[a](https://wa.me/6512~3456)', '<a href="mailto:jo%40~example.org">',
                   '[a](https://docs.google.com%2Fdocument%2Fd%2F1abc~defghijk)'), 1)

    def test_typeset_text_passes(self):
        self.hits(('2019\u20132024, 10\u201315 px, 1080\u00a0by\u00a01920', '50&nbsp;000 to 75&nbsp;000', '\u20b91,20,000 \u2013 \u20b92,55,000', '2026\u201112\u201123',
                   'width: 50%25; url(%23grad)', '"%-14s %02d %5d%%"', 'https://example.org/a%20b?x=1%2C2', '12345\t67890'), 0)

    def missed(self, samples, label='', form='x %s y\n'):
        """Put each sample in its own file and scan once. Give back those that no finding of this kind names."""
        for i, text in enumerate(samples):
            self.put('s/n%d.md' % i, form % text.replace('~', ''))
        out = '\n'.join(x for x in self.scan().stdout.split('\n\n') if x.startswith('FOUND: ' + label))
        shutil.rmtree(os.path.join(self.dir, 's'))
        return [x for i, x in enumerate(samples) if './s/n%d.md:' % i not in out]

    def found(self, label, samples):
        """Each sample is found with text round it, and as the whole line."""
        for form in ('x %s y\n', '%s\n'):
            with self.subTest((label, form)):
                self.assertEqual(self.missed(samples, label, form), [])

    def test_hidden_mail_is_found(self):
        self.found('mail address', (
            'jo @~ example.org', 'jo@~ example.org', 'jo ~@example.org', 'jo@~example .org', 'jo@~example. org', 'jo@~exam ple.org',
            'jo\t@~\texample.org', 'jo\u00a0@~\u2009example.org', 'jo@~ mail . example . co.uk', 'JO @~ EXAMPLE . ORG', 'Jo @~ Example.Org',
            'jo@~<b>example.org</b>', 'jo<span>@~</span>example.org', 'jo<!-- x -->@~example.org', 'jo@~**example**.org', 'jo&#64;~ example.org',
            'jo@~\nexample.org', 'jo\n@~example.org', 'jo@~\r\n  example.org', 'jo@~example\n.org', 'jo@~example.\norg', 'jo\n@~\nexample.org',
            '> jo@~\n> example.org', '# jo@~\n# example.org', 'jo@~<br>\nexample.org', 'jo@~\n\nexample.org', 'jo at~ example\ndot org',
            'jo at~ example dot org', 'jo [at]~ example [dot] org', 'jo(at)~example.org', 'Jo AT~ Example DOT org', 'jo@~example dot org', '| jo@ ~| example.org |', '<td>jo@</td>~<td>example.org</td>',
            'jo <at>~ example <dot> org', 'jo at~ mail dot example dot co dot uk', 'jo-at-~example-dot-org', 'jo_at_~example_dot_org'))
        self.put('a.md', 'one\nmail jo@' + '\nexample.org\n')
        self.assertIn('./a.md:2:jo' + AT + 'example.org\n', self.scan().stdout)   # the line where it starts

    def test_hidden_credits_pass(self):
        mail = 'jo' + AT + 'example.org'
        self.put('credits.json', json.dumps({'name': 'Jo', 'email': mail, 'phone': ''}, indent=2) + '\n')
        self.put('a.md', 'jo ' + AT + ' example.org\n')
        self.assertEqual(self.scan().returncode, 0, self.scan().stdout)

    def test_more_phones_are_found(self):
        self.found('phone number', ('98765.~43210', '98765 -~ 43210', '9876 543 ~210', '9876.543.~210', '9123~4567', '9123 ~4567', '6123-~4567',
                                    '7946 ~0958', '8123~4560', '2345 ~6789', 'No.9123 ~4567'))

    def test_more_ids_are_found(self):
        self.found('card or ID number', (
            'abcpe~1234f', 'Abcpe~1234F', 'AB 12 34 ~56 C', 'AB123~456C', 'ab123~456c', 'AB-12-34-~56-C', 'MORGA~657054SM9IJ',
            'S1234~567D', 's1234~567d', 'T1234~567J', 'F1234~567N', 'G 1234~567 X', 'M1234~567-K', 'ab 12 34 ~56 c', 'ab-12-34-~56-c'))

    def test_bare_passwords(self):
        self.found('key or password', (
            'pa~ssword=hunter22', 'pa~ssword=correcthorse', 'pa~ssword: hunter2', 'Pa~ssword: hunter22', '**Pa~ssword:** hunter22', 'db_pa~ssword = hunter22',
            'pa~sswd=hunter22', 'p~wd: hunter22', 'pa~ssphrase: correct7horse', 'the pa~ssword is hunter22', '| pa~ssword | hunter22 |', 'pa~ssword: `hunter22`',
            'se~cret=abcdefgh', 'to~ken: abc12345', 'ap~i_key=abcdefgh', 'ap~ikey: abc12345', 'https://example.org/?to~ken=abcdefgh', 'pa~ssword := Pa$$w0rd1',
            'PA~SSWORD: 7hunters', 'pa~ssword: \npa~ssword: correcthorsebattery\n',
            'pa~ssword=value', 'pa~ssword=letmein', 'pa~ssword=secret', 'pa~ssword=hunter', 'pa~ssword=abc123', 'pa~sswd: abc123', "pa~ssword='letmein'",
            'pa~ssword="letmein"', '<b>Pa~ssword</b>: hunter22', '<td>Pa~ssword</td><td>hunter22</td>'))
        # The value sits on a later line.
        self.assertEqual(self.missed(('pa~ssword:\n  hunter22', '**Pa~ssword:**\n\n`hunter22`', 'pa~ssword =\nhunter22'), 'key or password', '%s\n'), [])

    def test_line_shows_once(self):
        self.put('a.md', 'pa' + 'ssword = "hunter2hunter2"\n')
        self.assertEqual(self.scan().stdout.count('a.md:1:'), 1)


    def test_shorter_ids_are_found(self):
        self.found('long id or token', ('a1B2c3D4e5F6g7~H8i9J0k1L2m3N', 'a1b2c3d4e5~f6a7b8c9d0', 'Ab3-x9_Qz7Lm2~Pq8Rt4w', 'g' * 30, 'a1b2c3d4-e5f6a7b8~-c9d0e1f2a'))

    def test_more_links_are_found(self):
        self.found('private link', (
            'https://www.notion.~so/acme/plan', 'https://acme.notion.~site/plan', 'https://app.notion.~com/p/x', 'https://app.box.~com/s/abc',
            'https://acme.app.box.~com/file/12', 'https://box.~com/s/abc', 'https://1drv.~ms/w/abc', 'https://onedrive.live.~com/?id=1',
            'https://acme-my.sharepoint.~com/personal/x', 'https://www.figma.~com/design/abc/x', 'https://figma.~com/file/abc', 'https://www.notion.~com/acme/Plan-123',
            'https://notion.~com/p/abc', 'https://app.box.~com/embed/s/abc', 'https://d.docs.live.~net/abc/file.docx', 'HTTPS://WWW.NOTION.~SO/acme', 'box.~com/s/abc'))

    def test_addresses_are_found(self):
        self.found('private network address', ('10.1.~2.3', '192.168.~0.1:8080', '172.16.~5.4', 'at 172.31.~5.4.', 'fd12:3456:~789a::1', 'fd00:~:1', 'fd12:3456:~789a::1/48', 'http://10.0.~0.1/x'))
        self.found('street address', (
            '221B ~Baker Street', '12 ~Long Hill Rd', '350 ~5th Avenue', '12/3 ~MG Road', '9, ~Acacia Lane', '12 ~baker street', '12 ~Oak Drive', '4 ~BAKER STREET',
            "12 ~O'Neill Road", '12, St ~Mary\u2019s Road', '12 ~B\u00fcchner Street', '12 ~\u00c9lys\u00e9e Road', '12 ~Elm Close, York', '12 ~Elm Court.'))
        self.assertEqual(self.missed(('12 ~Elm Close', '3 ~Park Place'), 'street address', '%s\n'), [])

    def test_plain_lines_pass(self):
        """Text that is near a new pattern and holds nothing private."""
        plain = (
            'Ask the tests. Then read @example, a handle', '    @unittest.skipIf(x)\n    def a():', 'pass\n' + '@functools.wraps(f)', 'use actions/checkout@v4. In CI it runs',
            'npm install pkg@latest README.md', 'look at the dot in the middle', 'Read it at example.org today', 'sold 3 @ 10.50 in all', 'a @ b.T',
            '3840 2160', '2026-2027', '20261228', '8000-9000', '1920x1080', '#91234567', '0.91234567', 'version 10.2.3', '1.10.0.0.1', '172.32.0.1',
            'Long id or token: 28 letters', 'Password: required', 'token = get_token()', 'password: $DB_PASS1', 'secret: ${{ secrets.KEY1 }}',
            'token: string', 'tokens: 12345678', 'password=args[1]', 'PASSWORD=$PASS1234', 'Keep the password safe', '<input type="password" id="pass-field1">',
            'sample-model-4-with-a-plan', '2026-12-28-letter-notes', 'Screenshot-2026-12-28-at', 'getElementsByClassName', 'x86_64-unknown-linux-gnu',
            '3 Google Drive links', 'Step 2 on the road', '5 steps down the street', 'https://www.notion.com/help', 'https://www.box.com/home', 'figma.com/community',
            'A sandbox.com/s/x link', 'AB 12 34', 'S1234567')
        self.assertEqual([x for x in plain if x not in self.missed(plain)], [])

    def test_near_misses_pass(self):
        """Dates, amounts, design tokens, names in code and common phrases."""
        plain = (
            '25122026', '31121999', '28022026', '$45678901', '\u00a345678901', '\u20ac45678901', '\u20b945678901',
            'design token: #FF00AA11', 'Token: fds-blue-500', 'token: blue-500', 'token = spacing-4x', 'token: 10px20px', 'token | 2026-12-31', 'max_token = 8192000',
            'password: process.env.DB_PASS', 'apiKey: process.env.API_KEY1', 'password = self.password', 'password=config.db_pass1',
            '2 Column Layout Close', '4 Tap Close', 'Section 4 Market Place', '4 Large Square tiles', '24 Hour Place', '10 Best Street food',
            '2 Shared Drive links', '1 External Drive', '4 Lane Highway', '5 open street', '12 wrong road', '4 \u2013 Street', '3 \u2022 Road',
            'to 12 34 56 a', 'https://www.notion.com/help/guides', 'https://www.notion.com/en-gb/product/ai', 'utf8-to-utf16-converter')
        self.assertEqual([x for x in plain if x not in self.missed(plain)], [])

    def test_passed_text_is_narrow(self):
        """Harmless text never clears the rest of its line or its value."""
        self.found('phone number', ('25122026 and 9123~4567', '$45678901 or 9123~4567', '+65 2512~2026', '4512~2026'))
        self.found('key or password', ('to~ken: blue-500X9zQ1', 'token: blue-500, pa~ssword: hunter22', 'pa~ssword = self.password, pa~ssword = hunter22',
                                       'pa~ssword: blue-500', 'se~cret: 2026-12-31', 'pa~ssword: self.x-9Kj2'))
        self.found('street address', ('2 Shared Drive, 12 ~Oak Drive', '12 wrong road, 12 ~baker street'))

    def test_long_line_ends(self):
        self.put('a.md', 'a' * 300000 + ' ' * 50000 + '<!--' * 20000 + 'jo ' + AT + ' example.org\n')
        done = subprocess.run(['sh', SCAN, self.dir], capture_output=True, text=True, timeout=60)
        self.assertIn('FOUND: mail address', done.stdout)

    def test_many_addresses_end(self):
        """The time once grew with the square of the count: 34 seconds for this line."""
        path = self.put('a.md', ' '.join('user%d%sex%d.example' % (i, AT, i) for i in range(16000)) + '\n')
        done = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'fold.py'), path], capture_output=True, text=True, timeout=20)
        self.assertEqual((done.returncode, done.stdout), (0, ''))   # grep finds them as typed, and no part of one shows

    def test_failed_sed_stops_it(self):
        stub = os.path.dirname(self.put('bin/sed', '#!/bin/sh\ncase "$*" in *wrong*) exit 1 ;; esac; exec %s "$@"\n' % shutil.which('sed')))
        os.chmod(os.path.join(stub, 'sed'), 0o755)
        done = self.scan(PATH=stub + os.pathsep + os.environ['PATH'])
        self.assertEqual((done.returncode, 'clean' in done.stdout), (2, False), done.stderr)

    def test_pinned_action_passes(self):
        pin = '0123a' * 8
        for name, line, want in (
                ('.github/workflows/a.yml', '      - uses: actions/checkout@%s # v1.2.3', 0), ('.github/workflows/a.yaml', '        uses: a/b/c@%s', 0),
                ('.github/workflows/a.yml', '      - run: x %s', 1), ('.github/workflows/a.yml', '      - uses: a/b@%s0', 1),
                ('.github/workflows/a.yml', '      - uses: a/b@%s # ' + pin, 1), ('notes.yml', '      - uses: a/b@%s', 1)):
            with self.subTest((name, line)):
                path = self.put(name, line % pin + '\n')
                self.assertEqual(self.scan().returncode, want, self.scan().stdout)
                os.remove(path)

    def test_failed_fold_stops_it(self):
        stub = os.path.dirname(self.put('bin/python3', '#!/bin/sh\nexit 1\n'))
        os.chmod(os.path.join(stub, 'python3'), 0o755)
        done = self.scan(PATH=stub + os.pathsep + os.environ['PATH'])
        self.assertEqual((done.returncode, 'clean' in done.stdout), (2, False), done.stderr)

    def test_private_word_odd_space(self):
        with tempfile.TemporaryDirectory() as t:
            words = os.path.join(t, 'words.txt')
            with open(words, 'w', encoding='utf-8') as f:
                f.write('Acme Plan\n')
            self.put('a.md', 'the Acme\u00a0Plan is here\n')
            self.assertEqual(self.scan(DENYLIST=words).returncode, 1)

    def test_every_file_is_read(self):
        leak = 'jo' + AT + 'example.org'
        for name, text in (('x/dist/a.md', leak), ('x/leakscan.sh', leak), (leak + '.txt', 'hi')):
            with self.subTest(name):
                path = self.put(name, text + '\n')
                self.assertEqual(self.scan().returncode, 1)
                os.remove(path)

    def test_binary_files_are_named(self):
        self.put('a.bin', b'jo\x00\x01')
        self.assertIn('a.bin', self.scan().stdout)

    def test_strict_stops_on_unread(self):
        label = 'FOUND: files the scan could not read in full'
        self.assertEqual(self.scan(STRICT='1').returncode, 0)
        self.put('a.bin', b'jo\x00\x01')
        loose, strict = self.scan(STRICT=''), self.scan(STRICT='1')
        self.assertEqual(loose.returncode, 0)
        self.assertIn('NOT READ IN FULL', loose.stdout)
        self.assertNotIn(label, loose.stdout)
        self.assertEqual(strict.returncode, 1)
        self.assertIn(label, strict.stdout)
        self.assertIn('a.bin', strict.stdout)
        self.assertNotIn('clean', strict.stdout)

    def test_python_cache_is_read(self):
        # Text under a folder or a file named __pycache__ is read. Only real cache files are skipped, and named.
        mail = 'jo' + AT + 'example.org'
        for name in ('a/__pycache__/notes.md', 'b/__pycache__'):
            with self.subTest(name):
                path = self.put(name, 'x ' + mail + ' y\n')
                self.assertEqual(self.scan().returncode, 1)
                self.assertEqual(self.scan(STRICT='1').returncode, 1)
                os.remove(path)
        self.put('x/__pycache__/a.cpython-313.pyc', b'\x00\x01\x02')
        done = self.scan(STRICT='1')
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(done.stdout.count('SKIPPED (Python cache, never shipped): ./x/__pycache__/a.cpython-313.pyc\n'), 1)
        self.put('x/a.pyc', b'\x00')
        done = self.scan(STRICT='1')
        self.assertEqual(done.returncode, 1)
        self.assertIn('FOUND: files the scan could not read in full\n./x/a.pyc', done.stdout)

    def test_strict_skips_finder(self):
        self.put('x/.DS_Store', b'\x00\x00\x00\x01Bud1\x00')
        done = self.scan(STRICT='1')
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(done.stdout.count('SKIPPED (Finder file, never shipped): ./x/.DS_Store\n'), 1)
        for name in ('x/a.DS_Store', 'x/.DS_Store2', 'x/.ds_store', '.DS_Store/a.bin'):
            with self.subTest(name):
                path = self.put(name, b'\x00')
                done = self.scan(STRICT='1')
                self.assertEqual(done.returncode, 1)
                self.assertIn('FOUND: files the scan could not read in full\n./' + name, done.stdout)
                os.remove(path)

    def test_odd_byte_hides_nothing(self):
        self.put('a.md', b'caf\351 jo' + AT.encode() + b'example.org\n')
        self.assertEqual(self.scan(LC_ALL='C.UTF-8').returncode, 1)

    def test_odd_byte_in_a_name(self):
        path = os.fsencode(self.dir) + b'/caf\xe9 jo' + AT.encode() + b'example.org.md'
        try:
            open(path, 'wb').close()
        except OSError:
            self.skipTest('this disk takes UTF-8 names only')
        done = self.scan(LC_ALL='C.UTF-8')
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout.count('example.org.md'), 1)
        self.assertNotIn('clean', done.stdout)

    def test_late_zero_byte_named(self):
        self.put('late.md', b'plain line\n' * 20000 + b'\x00\njo' + AT.encode() + b'example.org\n')
        done = self.scan()
        self.assertIn('NOT READ IN FULL', done.stdout)
        self.assertIn('late.md', done.stdout)

    @unittest.skipIf(getattr(os, 'geteuid', lambda: 0)() == 0, 'root can open every file')
    def test_locked_file_is_named(self):
        os.chmod(self.put('locked.md', 'x\n'), 0)
        done = self.scan()
        self.assertIn('NOT READ IN FULL', done.stdout)
        self.assertIn('locked.md', done.stdout)

    @unittest.skipIf(getattr(os, 'geteuid', lambda: 0)() == 0, 'root can open every folder')
    def test_locked_folder_stops_it(self):
        shut = os.path.dirname(self.put('shut/a.md', 'x\n'))
        os.chmod(shut, 0)
        self.addCleanup(os.chmod, shut, 0o700)
        done = self.scan()
        self.assertEqual(done.returncode, 2)
        self.assertNotIn('clean', done.stdout)

    def test_failed_walk_stops_it(self):
        """A stand-in find does the walk, then fails. This works as root too."""
        with tempfile.TemporaryDirectory() as t:
            fake = os.path.join(t, 'find')
            with open(fake, 'w', encoding='utf-8') as f:
                f.write('#!/bin/sh\n"%s" "$@"\nexit 1\n' % shutil.which('find'))
            os.chmod(fake, 0o755)
            done = self.scan(PATH=t + os.pathsep + os.environ['PATH'])
            self.assertEqual(done.returncode, 2)
            self.assertIn('could not walk every folder', done.stderr)
            self.assertNotIn('clean', done.stdout)

    def test_failed_grep_stops_it(self):
        # The first stand-in fails at once. The second fails on one pattern only.
        real = shutil.which('grep')
        for body in ('exit 2', 'case "$*" in *dropbox*) exit 2 ;; esac; exec %s "$@"' % real):
            with self.subTest(body):
                stub = os.path.dirname(self.put('bin/grep', '#!/bin/sh\n%s\n' % body))
                os.chmod(os.path.join(stub, 'grep'), 0o755)
                done = self.scan(PATH=stub + os.pathsep + os.environ['PATH'])
                self.assertEqual((done.returncode, 'clean' in done.stdout), (2, False), done.stderr)

    def test_private_list_spaces(self):
        self.put('a.md', 'the Acme Plan is here\n')
        words = os.path.join(tempfile.mkdtemp(), 'words.txt')
        self.addCleanup(shutil.rmtree, os.path.dirname(words))
        with open(words, 'w', encoding='utf-8') as f:
            f.write('  acme plan \t\r\n')
        self.assertEqual(self.scan(DENYLIST=words).returncode, 1)

    def test_missing_is_not_clean(self):
        gone = os.path.join(self.dir, 'gone')
        self.assertEqual(self.scan(gone).returncode, 2)
        self.assertEqual(self.scan(DENYLIST=gone).returncode, 2)

    def test_private_list_odd_byte(self):
        with tempfile.TemporaryDirectory() as t:
            words = os.path.join(t, 'words.txt')
            with open(words, 'w', encoding='utf-8') as f:
                f.write('Zorble\n\u00c9clair\n')
            self.put('a.md', b'caf\351 zorble\n')
            self.put('b.md', 'plain zorble\nan \u00e9clair deal\n')
            done = self.scan(DENYLIST=words, LC_ALL='C.UTF-8')
            self.assertEqual(done.returncode, 1)
            for hit in ('a.md:1:', 'b.md:1:', 'b.md:2:'):
                self.assertEqual(done.stdout.count(hit), 1, done.stdout)
            self.assertEqual(self.scan(DENYLIST=words, LC_ALL='C.UTF-8', ALLOW='zorble').stdout.count('a.md:1:'), 0)

    def test_private_list_with_bom(self):
        with tempfile.TemporaryDirectory() as t:
            words = os.path.join(t, 'words.txt')
            with open(words, 'wb') as f:
                f.write(b'\xef\xbb\xbfZorble\r\nmumble\r\n')
            self.put('a.md', 'the zorble deal\n')
            self.put('zorble.md', 'hi\n')
            self.put('b.md', 'the mumble deal\n')
            for locale in ('C', 'C.UTF-8'):
                with self.subTest(locale):
                    done = self.scan(DENYLIST=words, LC_ALL=locale)
                    self.assertEqual(done.returncode, 1)
                    for hit in ('./a.md:1:', './zorble.md\n', './b.md:1:'):
                        self.assertEqual(done.stdout.count(hit), 1, done.stdout)

    def test_wide_list_stops(self):
        with tempfile.TemporaryDirectory() as t:
            words = os.path.join(t, 'words.txt')
            self.put('a.md', 'the zorble deal\n')
            for code in ('utf-16', 'utf-16-le', 'utf-16-be', 'utf-32'):
                with self.subTest(code):
                    with open(words, 'wb') as f:
                        f.write('Zorble\r\nmumble\r\n'.encode(code))
                    done = self.scan(DENYLIST=words)
                    self.assertEqual(done.returncode, 2)
                    self.assertEqual(done.stdout, '')
                    self.assertEqual(done.stderr, 'leak scan: the private word list is not plain text. Save it as UTF-8.\n')

    def test_latin_1_private_list(self):
        warning = 'the private word list is not valid UTF-8'
        with tempfile.TemporaryDirectory() as t:
            words = os.path.join(t, 'words.txt')
            for text in (b'caf\xe9\r\nZorble\r\n', b'Zorble\ncaf\xe9\n'):
                with self.subTest(text):
                    with open(words, 'wb') as f:
                        f.write(text)
                    self.put('a.md', b'the caf\xe9 deal\n')
                    self.put('b.md', b'the zorble deal\n')
                    done = self.scan(DENYLIST=words, LC_ALL='C.UTF-8')
                    self.assertEqual(done.returncode, 1)
                    self.assertEqual(done.stdout.count('a.md:1:'), 1)
                    self.assertEqual(done.stdout.count('b.md:1:'), 1)
                    self.assertEqual(done.stderr.count('\n'), 1, done.stderr)
                    self.assertIn(warning, done.stderr)
            with open(words, 'w', encoding='utf-8') as f:
                f.write('caf\u00e9\n')
            self.assertNotIn(warning, self.scan(DENYLIST=words, LC_ALL='C.UTF-8').stderr)

    def test_private_list(self):
        with tempfile.TemporaryDirectory() as t:
            words = os.path.join(t, 'words.txt')
            with open(words, 'wb') as f:
                f.write(b'Zorble\r\n\r\n')
            self.assertEqual(self.scan(DENYLIST=words).returncode, 0)
            self.put('a.md', 'the zorble deal\n')
            self.assertEqual(self.scan(DENYLIST=words).returncode, 1)
            self.assertEqual(self.scan(DENYLIST=words, ALLOW='zorble deal').returncode, 0)
            self.assertEqual(self.scan(DENYLIST=words, ALLOW='Name One\n\nzorble deal\n').returncode, 0)
            for allow in ('Name One\n\nName Two', 'Name One\n \nName Two', '\n', ' '):
                with self.subTest(allow):
                    self.assertEqual(self.scan(DENYLIST=words, ALLOW=allow).returncode, 1)

    def listed(self, words, **env):
        """Scan with this private list, and give back the exit code and the text."""
        with tempfile.TemporaryDirectory() as t:
            path = os.path.join(t, 'words.txt')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(words)
            done = self.scan(DENYLIST=path, **env)
        return done.returncode, done.stdout + done.stderr

    def test_allow_is_narrow(self):
        words = 'Zorble\nMumble\nZorble Plan\n'
        for text, allow, want in (
                ('by Zorble, for mumble', 'Zorble', 1), ('by Zorble, for zorble', 'Zorble', 1), ('by Zorble Plan', 'Zorble', 1),
                ('by Zorble', 'Zorb', 1), ('by Zorble', 'by', 1), ('by Zorble, with Zorble', 'Zorble', 0),
                ('by Zorble, for Mumble', 'Zorble\nMumble', 0), ('by Zorble Plan', 'Zorble Plan', 0)):
            with self.subTest((text, allow)):
                self.put('a.md', text + '\n')
                code, out = self.listed(words, ALLOW=allow)
                self.assertEqual((code, 'a.md:1:' in out), (want, want == 1), out)
        # An allowed name in the path does not pass the words in the file.
        os.remove(os.path.join(self.dir, 'a.md'))
        self.put('Zorble/a.md', 'the mumble deal\n')
        self.assertEqual(self.listed(words, ALLOW='Zorble')[0], 1)

    def test_accents_need_no_locale(self):
        for locale in ('C', 'POSIX', 'C.UTF-8', 'no_SUCH.UTF-8'):
            for word, text in (('Zo\u00e9', 'for ZO\u00c9 now'), ('ZO\u00c9', 'for zo\u00e9 now'), ('Zo\u00e9', 'for ZOE\u0301 now'),
                               ('\u00c9clair Plan', 'an \u00e9clair  plan'), ('Zo\u00e9', 'for ZO&Eacute; now')):
                with self.subTest((locale, ascii(word), ascii(text))):
                    self.put('a.md', text + '\n')
                    code, out = self.listed(word + '\n', LC_ALL=locale)
                    self.assertEqual((code, 'a.md:1:' in out), (1, True), out)
        self.assertEqual(self.listed('\u00a0\n')[0], 2)   # a list of blanks is never clean
        self.put('a.md', 'for zoe now\n')
        self.assertEqual(self.listed('Zo\u00e9\n', LC_ALL='C')[0], 0)
        os.remove(os.path.join(self.dir, 'a.md'))
        self.put('ZO\u00c9.md', 'hi\n')
        self.assertEqual(self.listed('Zo\u00e9\n', LC_ALL='C')[0], 1)

    def test_links_are_named(self):
        mail = 'jo' + AT + 'example.org'
        for name, target, loose in ((mail, 'a.md', 1), ('a', '/home/' + 'jo/notes.md', 1), ('a', 'gone', 0), ('zorble', 'a.md', 0),
                                    ('dist', 'a.md', 0)):
            with self.subTest((name, target)):
                path = os.path.join(self.dir, name)
                os.symlink(target, path)
                done = self.scan(STRICT='')
                self.assertEqual(done.returncode, loose, done.stdout)
                self.assertIn('NOT FOLLOWED (links, look at these by hand):\n./' + name, done.stdout)
                done = self.scan(STRICT='1')
                self.assertEqual((done.returncode, 'clean' in done.stdout), (1, False))
                self.assertIn('FOUND: links, which the scan does not follow\n./' + name, done.stdout)
                self.assertEqual(self.listed('zorble\n')[0], 1 if name == 'zorble' else loose)
                os.remove(path)


class Shipped(unittest.TestCase):
    def test_workflow_is_pinned(self):
        """A moved tag could change the code that runs. So each action names a full commit."""
        with open(os.path.join(ROOT, '.github', 'workflows', 'check.yml'), encoding='utf-8') as f:
            text = f.read()
        uses = re.findall(r'uses: *(.*)', text)
        self.assertTrue(uses)
        for line in uses:
            self.assertRegex(line, r'^[\w.-]+/[\w./-]+@[0-9a-f]{40} # v\d')
        self.assertIn('permissions:\n  contents: read\n', text)

    def test_finder_never_in_git(self):
        """The strict scan skips these files, so git must never take one."""
        with open(os.path.join(ROOT, '.gitignore'), encoding='utf-8') as f:
            lines = f.read().splitlines()
        self.assertIn('.DS_Store', lines)
        self.assertNotIn('!.DS_Store', lines)

    def skills(self):
        return sorted(n for n in os.listdir(os.path.join(ROOT, 'skills')) if n != '.DS_Store')

    def test_dist_matches_sources(self):
        """Edit a skill, then run sh tools/pack.sh, or this fails."""
        self.assertEqual(sorted(n for n in os.listdir(os.path.join(ROOT, 'dist')) if n != '.DS_Store'), sorted(n + '.zip' for n in self.skills()))
        for name in self.skills():
            src = os.path.join(ROOT, 'skills', name)
            want = {'%s/CREDITS.md' % name: os.path.join(ROOT, 'CREDITS.md')}
            for base, dirs, files in os.walk(src):
                dirs[:] = [d for d in dirs if d != '__pycache__']
                for f in files:
                    if f != '.DS_Store':
                        path = os.path.join(base, f)
                        want['%s/%s' % (name, os.path.relpath(path, src))] = path
            with zipfile.ZipFile(os.path.join(ROOT, 'dist', name + '.zip')) as z:
                self.assertEqual(sorted(n for n in z.namelist() if not n.endswith('/')), sorted(want))
                for member, path in want.items():
                    with open(path, 'rb') as f:
                        self.assertEqual(z.read(member), f.read(), '%s: run sh tools/pack.sh' % member)

    def test_finder_files_ignored(self):
        """Runs the other two tests on a copy with a .DS_Store in both folders."""
        with tempfile.TemporaryDirectory() as t:
            copy = os.path.join(t, 'repo')
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            for name in ('skills', 'dist'):
                with open(os.path.join(copy, name, '.DS_Store'), 'wb') as f:
                    f.write(b'\x00')
            done = subprocess.run([sys.executable, os.path.join('tests', 'test_tools.py'),
                                   'Shipped.test_dist_matches_sources', 'Shipped.test_headers_match_listing'],
                                  cwd=copy, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)

    def test_headers_match_listing(self):
        with open(os.path.join(ROOT, '.claude-plugin', 'marketplace.json'), encoding='utf-8') as f:
            listed = {p['name']: p['description'] for p in json.load(f)['plugins']}
        for name in self.skills():
            with open(os.path.join(ROOT, 'skills', name, 'SKILL.md'), encoding='utf-8') as f:
                top, head, _ = f.read().split('---\n', 2)
            self.assertEqual(top, '', name)
            fields = dict(line.split(': ', 1) for line in head.splitlines())
            self.assertEqual(sorted(fields), ['description', 'license', 'name'], name)
            self.assertEqual(fields['name'], name)
            text = fields['description']
            if text.startswith('"'):
                text = json.loads(text)
            else:
                self.assertNotIn(': ', text, 'quote a description that holds a colon')
            self.assertLessEqual(len(text), 1024)
            # A bundle plugin may share a name with its router skill.
            # So compare only lone skills.
            if name in listed and '%s-' % name not in ' '.join(self.skills()):
                self.assertEqual(text, listed[name], name)


@unittest.skipIf(shutil.which('zip') is None, 'zip is not installed')
class Release(unittest.TestCase):
    """The checks run on a copy that has no tests folder of its own."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        for name in ('skills', 'tools', '.claude-plugin'):
            shutil.copytree(os.path.join(ROOT, name), os.path.join(self.dir, name),
                            ignore=shutil.ignore_patterns('.DS_Store'))
        for name in ('LICENSE', 'CREDITS.md', 'README.md', 'credits.json'):
            shutil.copy(os.path.join(ROOT, name), self.dir)
        os.makedirs(os.path.join(self.dir, 'tests'))
        with open(os.path.join(self.dir, 'tests', 'test_ok.py'), 'w', encoding='utf-8') as f:
            f.write('import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n')

    def path(self, *parts):
        return os.path.join(self.dir, *parts)

    def write(self, *parts):
        os.makedirs(os.path.dirname(self.path(*parts)), exist_ok=True)
        with open(self.path(*parts), 'w', encoding='utf-8') as f:
            f.write('x\n')

    def release(self):
        return subprocess.run(['sh', 'tools/release.sh'], cwd=self.dir, capture_output=True, text=True)

    def test_clean_copy_passes(self):
        self.write('skills', 'tuli', '__pycache__', 'a.pyc')
        self.write('skills', '.DS_Store')
        self.write('dist', '.DS_Store')
        done = self.release()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        with zipfile.ZipFile(self.path('dist', 'tuli.zip')) as z:
            self.assertFalse([n for n in z.namelist() if 'pyc' in n or 'DS_Store' in n])

    def test_private_build_stops(self):
        self.write('skills', 'tuli', 'Private.md')
        done = subprocess.run(['sh', 'tools/pack.sh'], cwd=self.dir, capture_output=True, text=True)
        self.assertEqual((done.returncode, os.path.exists(self.path('dist', 'tuli.zip'))), (1, False), done.stdout)

    def test_guard_file_anywhere(self):
        for parts in (('PRIVATE.md',), ('notes', 'deep', 'Private.md'), ('docs', 'private.MD'), ('dist', 'x', 'PRIVATE.md')):
            with self.subTest(parts):
                self.write(*parts)
                done = self.release()
                self.assertEqual((done.returncode, 'PRIVATE BUILD FOUND' in done.stdout, '/'.join(parts) in done.stdout),
                                 (1, True, True), done.stdout)
                self.assertFalse(os.path.exists(self.path('dist', 'tuli.zip')))
                os.remove(self.path(*parts))

    def edit(self, name, old, new):
        with open(self.path(*name.split('/')), encoding='utf-8') as f:
            text = f.read()
        self.assertIn(old, text)
        with open(self.path(*name.split('/')), 'w', encoding='utf-8') as f:
            f.write(text.replace(old, new))

    def listed(self):
        done = subprocess.run([sys.executable, '-I', 'tools/listed.py'], cwd=self.dir, capture_output=True, text=True)
        return done.returncode, done.stdout

    def test_withdrawn_skill_stops(self):
        """The folder, the README row and the ship lines go. The marketplace entry stays behind."""
        shutil.rmtree(self.path('skills', 'ration'))
        for name in ('README.md', 'tools/ship.txt'):
            with open(self.path(*name.split('/')), encoding='utf-8') as f:
                lines = [x for x in f if 'ration' not in x]
            with open(self.path(*name.split('/')), 'w', encoding='utf-8') as f:
                f.writelines(lines)
        done = self.release()
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn('NO SUCH SKILL: ./skills/ration in .claude-plugin/marketplace.json', done.stdout)

    def test_every_listing_read(self):
        market = '.claude-plugin/marketplace.json'
        self.assertEqual(self.listed(), (0, ''))
        for name, old, new, why in (
                (market, '"./skills/tuli"', '"./skills/Tuli"', 'NO SUCH SKILL: ./skills/Tuli'),
                (market, '"./skills/tuli"', '"./skills/"', 'NO SUCH SKILL: ./skills/ in'),
                (market, '"./skills/tuli"', '', 'LISTS NO SKILL: tuli'),
                ('README.md', '(dist/tuli.zip)', '(dist/gone.zip)', 'NO SUCH SKILL: dist/gone.zip'),
                ('README.md', '(skills/tuli)', '(skills/gone)', 'NO SUCH SKILL: skills/gone'),
                ('README.md', 'install tuli ', 'install gone ', 'FOR NO PLUGIN: gone')):
            with self.subTest(new):
                self.edit(name, old, new)
                code, out = self.listed()
                self.assertEqual((code, why in out), (1, True), out)
                self.edit(name, new, old) if new else shutil.copy(os.path.join(ROOT, market), self.path('.claude-plugin'))

    def test_every_readme_form_read(self):
        here = 'https://github.com/arbx10/raicut-skills/'
        for line, why in (
                ('<a href="skills/gone">g</a>', 'skills/gone'), ('[gone]: skills/gone', 'skills/gone'), ('[g](<skills/gone>)', 'skills/gone'), ('see `./skills/gone`.', 'skills/gone'),
                (here + 'tree/main/skills/gone', 'skills/gone'), (here + 'raw/main/dist/gone.zip', 'dist/gone.zip'),
                ('Run `/plugin install gone --marketplace arbx10/raicut-skills` now', 'NO PLUGIN: gone'), ('claude plugin install --scope user gone@riti', 'NO PLUGIN: gone'),
                ('/plugin install github@claude-plugins-official', ''), ('claude plugin install --scope user subah@riti', ''), ('claude plugin install -s user subah', ''),
                ('/plugin install fds --marketplace arbx10/ffs', ''), ('https://github.com/arbx10/ffs/tree/main/skills/fds', ''),
                ('/plugin install <name>', ''), ('Put it in skills/<name>, or in your skills directory.', ''), ('~/.claude/skills/mine', '')):
            with self.subTest(line):
                with open(self.path('README.md'), 'a', encoding='utf-8') as f:
                    f.write('\n%s\n' % line)
                code, out = self.listed()
                self.assertEqual((code, why in out), (1 if why else 0, True), out)
                shutil.copy(os.path.join(ROOT, 'README.md'), self.dir)

    def test_outside_plugin_passes(self):
        name = self.path('.claude-plugin', 'marketplace.json')
        with open(name, encoding='utf-8') as f:
            market = json.load(f)
        for source, want in (({'source': 'github', 'repo': 'example/ext'}, 0), ('./', 1)):
            with self.subTest(source):
                with open(name, 'w', encoding='utf-8') as f:
                    json.dump(dict(market, plugins=market['plugins'] + [{'name': 'ext', 'source': source}]), f)
                code, out = self.listed()
                self.assertEqual((code, 'LISTS NO SKILL: ext' in out), (want, want == 1), out)

    def pack(self):
        done = subprocess.run(['sh', 'tools/pack.sh'], cwd=self.dir, capture_output=True, text=True, errors='replace')
        return done.returncode, done.stdout + done.stderr

    def test_only_listed_files_ship(self):
        for name in ('notes.txt', 'node_modules/a.md', '__pycache__/a.md', 'SKILL.md~', 'a b.md', 'caf\u00e9.md'):
            with self.subTest(name):
                self.write('skills', 'tuli', *name.split('/'))
                code, out = self.pack()
                self.assertEqual((code, 'not in tools/ship.txt' in out), (1, True), out)
                self.assertFalse(os.path.exists(self.path('dist')))
                os.remove(self.path('skills', 'tuli', *name.split('/')))
        self.assertEqual(self.pack()[0], 0)

    def test_line_end_in_a_name(self):
        """zip reads one name on each line. The second half of this name is a file outside the repo."""
        outside = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, outside)
        with open(os.path.join(outside, 'a.txt'), 'w', encoding='utf-8') as f:
            f.write('private\n')
        self.write('skills', 'tuli', 'x\n' + outside, 'a.txt')
        code, out = self.pack()
        self.assertEqual((code, 'control character' in out, os.path.exists(self.path('dist'))), (1, True, False), out)

    def test_screen_codes_stay_out(self):
        self.write('skills', 'tuli', 'a\x1b[31m.md')
        code, out = self.pack()
        self.assertEqual((code, '\x1b' in out, 'a?[31m.md' in out), (1, False, True))

    def test_bad_list_stops(self):
        with open(self.path('tools', 'ship.txt'), encoding='utf-8') as f:
            good = f.read()
        self.write('skills', 'tuli', '.env')
        for line, why in (('../LICENSE', 'not plain paths'), ('tuli/../../x', 'not plain paths'), ('/etc/x', 'not plain paths'), ('tuli/.env', 'not plain paths'),
                          ('tuli/SKILL.md', 'there twice'), ('tuli/gone.md', '.env')):
            with self.subTest(line):
                with open(self.path('tools', 'ship.txt'), 'w', encoding='utf-8') as f:
                    f.write(good + line + '\n')
                code, out = self.pack()
                self.assertEqual((code, why in out), (1, True), out)
        os.remove(self.path('skills', 'tuli', '.env'))
        self.assertIn('but not in skills/', self.pack()[1])
        os.remove(self.path('tools', 'ship.txt'))
        self.assertIn('ship.txt is missing', self.pack()[1])

    def test_same_files_same_bytes(self):
        zips = []
        for mode, stamp in ((0o644, 10 ** 9), (0o600, 2 * 10 ** 9)):
            for base, dirs, files in os.walk(self.path('skills')):
                for name in dirs + files:
                    os.utime(os.path.join(base, name), (stamp, stamp))
                    os.chmod(os.path.join(base, name), 0o755 if name in dirs else mode)
            subprocess.run(['sh', 'tools/pack.sh'], cwd=self.dir, check=True, capture_output=True)
            with open(self.path('dist', 'tuli.zip'), 'rb') as f:
                zips.append(f.read())
        self.assertEqual(zips[0], zips[1])

    def test_stop_says_zips_changed(self):
        with open(self.path('tests', 'test_ok.py'), 'a', encoding='utf-8') as f:
            f.write('        self.fail()\n')
        done = self.release()
        self.assertEqual(done.returncode, 1)
        self.assertTrue(os.path.exists(self.path('dist', 'tuli.zip')))
        self.assertIn('The zips in dist/ were rebuilt', done.stdout)
        self.assertIn('git checkout -- dist', done.stdout)

    def test_finder_never_ships(self):
        for parts in (('.DS_Store',), ('skills', '.DS_Store'), ('skills', 'tuli', '.DS_Store'),
                      ('skills', 'tuli', 'sub', '.DS_Store'), ('dist', '.DS_Store')):
            os.makedirs(os.path.dirname(self.path(*parts)), exist_ok=True)
            with open(self.path(*parts), 'wb') as f:
                f.write(b'\x00\x00\x00\x01Bud1\x00')
        done = self.release()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('./skills/tuli/.DS_Store', done.stdout)
        for name in os.listdir(self.path('dist')):
            if name.endswith('.zip'):
                with zipfile.ZipFile(self.path('dist', name)) as z:
                    self.assertFalse([n for n in z.namelist() if 'DS_Store' in n])

    def test_unread_file_stops_it(self):
        with open(self.path('skills', 'tuli', 'a.bin'), 'wb') as f:
            f.write(b'jo\x00\x01')
        done = self.release()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn('a.bin', done.stdout)
        self.assertFalse(os.path.exists(self.path('dist', 'tuli.zip')))

    def test_link_out_stops_it(self):
        os.symlink(SCAN, self.path('skills', 'tuli', 'ref.md'))
        self.assertNotEqual(self.release().returncode, 0)
        self.assertFalse(os.path.exists(self.path('dist', 'tuli.zip')))

    def test_stray_files_stop_it(self):
        for parts in (('skills', 'tuli', '.env'), ('skills', 'tuli', 'private.md'), ('dist', 'gone.zip'),
                      ('skills', 'tuli', 'LICENSE'), ('skills', 'tuli', 'env.bak'), ('skills', 'tuli', 'SKILL.md.orig'),
                      ('skills', 'tuli', '#SKILL.md#'), ('skills', 'tuli', '.DS_Store', 'a.md')):
            with self.subTest(parts):
                self.write(*parts)
                self.assertNotEqual(self.release().returncode, 0)
                os.remove(self.path(*parts))
                if '.DS_Store' in parts:
                    os.rmdir(self.path(*parts[:-1]))
                shutil.copy(self.path('LICENSE'), self.path('skills', 'tuli', 'LICENSE'))


if __name__ == '__main__':
    unittest.main()
