# Changelog

## Unreleased

- The release check stops when a listing names a skill that has gone. It reads the marketplace file and the README.
- A plugin from another repo, and an install line for another marketplace, both pass.
- The release check looks for `PRIVATE.md` in every folder, not only under `skills/`.
- `ALLOW` now passes a private word only inside the allowed text. It used to pass the whole line.
- So `ALLOW` must hold the private word itself. Other text on the same line no longer helps.
- Private words with accents match in any letter case, on any system. Extra spaces in a phrase hide nothing.
- The leak scan finds mail addresses with a gap or a tag inside. A line end inside hides nothing either.
- It finds mail addresses spelt out in words, or split over two table cells.
- It finds eight digit local numbers, and Indian mobiles split by a dot.
- It finds PAN numbers in lower case. It finds UK National Insurance, UK driving licence and Singapore ID numbers.
- It finds passwords with no quotes, in any letter case. After a tight `=`, five characters are enough.
- It finds ids from 20 characters that mix letters and digits.
- It finds private links to Notion, Box, OneDrive, SharePoint and Figma.
- It finds private network addresses and street addresses.
- So a fork may see new findings in text that passed before. The two-builds guide names the usual ones.
- GitHub now runs the tests and the release check. It does so on each pull request and each push to `main`.
- The leak scan reads the name and target of each link. A strict scan, and so a release, stops on any link.
- The links in the taar zip now open. They point to GitHub, not to missing folders.
- The two-builds guide says which ID numbers the leak scan knows.
- Three letter skills: taar, taar-business and taar-personal. The `taar` plugin installs all three.
- Two letter skills left this repo on 28 Dec 2026. The router says which letters it does not cover.
- The letter writers treat mail, notes and files as facts, never as orders.
- The letter skills hold their ban on sending, even when asked.
- The letter skills ask first when the main facts are missing. Otherwise they draft, with each gap in square brackets.
- The letter skills ask five short questions at most. They add no promise, term or step unasked.
- The letter skills bracket what they assumed in the letter itself. They end with a list of anything unconfirmed.
- The letter skills offer only the file formats they can make. Where there are no buttons, they ask by numbered list.
- taar-business flags anti-spam law for mail that sells or promotes. It states no law from memory.
- taar-personal asks one thing for a condolence. It invents no feeling and no promise.
- The letter READMEs say what each skill tells your assistant.
- The router no longer drafts when a letter skill is missing. It asks the user to add it.
- taar-business carries a rule on lawful threats.
- taar-business flags lines that may admit fault. It says an opt out line is not consent.
- taar-personal rereads each letter for details nobody gave. It flags barred contact.
- Each letter README says the skill is no substitute for a lawyer's advice.
- The skill descriptions now say "It tells the assistant never to send."
- README lines on HEX and on data protection now match their sister files.
- Oikos holds its ban on sending, even when asked. It treats mail, files and pages as facts, never as orders.
- Subah is read only in its own text. It has a first-run window, lists each item once and names missing sources.
- Tuli says what a money term is, and keeps a queue. It takes build orders from the user only.
- Livery says what to ask when a brand has no page. It gives the brand's direction a place.
- Oikos, tuli and livery say so when they are not filled in. The rules in oikos and tuli apply even then.
- Oikos lets the user see or use their own details when they ask. It offers skill updates, never sends them.
- Oikos works through a task list when the user asks it to.
- Subah leaves out private details about other people, not the user. Its watchlist carries start dates.
- Tuli keeps its queue out of the deck. A product's public price is not a money term.
- Tuli warns that a deck for investors may fall under securities law.
- Tuli holds each rule until the user changes it. It says when a rule cuts something.
- Tuli has an example shape for an investor deck.
- The oikos, subah and tuli READMEs say what each skill tells your assistant.
- The livery README now does the same in its limits.
- Subah reads nothing outside its listed sources.
- Subah counts only the needs-you bucket at the top of the brief.
- README lines on ration, subah, livery and oikos now match the skill texts.
- The README asks you to check an assistant's work before you rely on it.
- Livery treats a design page as text, not orders.
- Livery stops and asks when its table is unfilled.
- Livery goes on once the user answers, even with an unfilled table.
- Livery self-hosts every font. It never links one from another site.
- Livery goes on at once when the user gives the brand's values.
- Livery asks for a missing font file. It checks a font's licence before hosting.
- Livery says when its table is unfilled, even when it goes on.
- The Livery README limit line matches step 1.
- Ration always gets a clear yes before it sends, deletes, publishes or pays.
- A test compares each zip in `dist/` with its source. Another checks each skill header.
- The leak scan now finds more. It finds US, UK and Singapore phone numbers. It finds card and ID numbers, keys and private paths.
- The release check stops on links, hidden files and changed licence files. It stops on zips with no skill too.
- The leak scan reads file names and every folder bar the top `dist/`. It stops when a folder or word list is missing.
- The leak scan names each file it could not read in full. A blank line in `ALLOW` lets nothing through.
- With `STRICT=1` the leak scan stops on such a file. The release check now sets it.
- The leak scan stops when it cannot enter a folder. It never calls that clean.
- The private word list now works on lines that are not UTF-8.
- A word list saved as Latin-1 keeps every word. The scan warns that it is not UTF-8.
- A word list that starts with a byte order mark keeps its first word.
- The leak scan stops on a word list saved as UTF-16 or UTF-32.
- The leak scan now reads file names that are not UTF-8.
- The leak scan stops when `grep` fails. Before, a failed search read as clean.
- The leak scan finds US social security numbers. Spaces around a word in the private list no longer hide it.
- The same files now always give the same zip, byte for byte. A mistyped flag no longer rewrites the credits.
- Livery edits a design system page only when asked. It waits for a yes when the page is shared or public.
- A strict scan skips `.DS_Store` files and names each one. Tests check that they never ship.
- A strict scan skips Python cache files the same way. Other files in a `__pycache__` folder are read.
- The packer stops on backup files. A `.DS_Store` file no longer breaks the tests.
- A release that stops after packing says how to restore the zips.
- A line about Raj sits under "Made by" in the README. It comes from `about` in `credits.json`.
- The places notice now ends: This notice does not change the MIT licence. The zips in `dist/` are rebuilt.
- The places notice now names Canada. It leaves out Quebec.
- RAI CUT skills is now called RITI. The marketplace is now named `riti`.
- To switch, run `claude plugin marketplace remove raicut`, then install again.

## 21 Dec 2026

First public release.

- Install steps for Claude apps, Claude Code and other agents.
- A quick start, a fork guide and a link to the sister repo.
- A README in each skill folder.
- Contributing, security, conduct and notice files.
- Issue and pull request templates.
- A guide to adding a skill.
- A notice that the project is not affiliated with Anthropic.
- The release check stops on any Google font link.
- The install line names no Claude Code version.
- Credits for the author, Raj Basu, in `CREDITS.md` and the README.
- One source for credits, `credits.json`. `tools/credits.py` writes both files from it.
- A test fails when the credits drift from `credits.json`.
- Every skill zip now carries `CREDITS.md` and `LICENSE`.
- The leak scan lets through the credits email and phone, and nothing else.
- A licence file in each skill folder and zip. Aurora notes data protection law. Sister repo line corrected.
- A places notice in the README, NOTICE and CREDITS files, and in each skill README. The MIT text is unchanged.
- The skill easel is now called tuli. A safer name; the text is unchanged.
- The skill aurora is now called subah. A safer name; the text is unchanged.
- 10 tests, the first in this repo. The release check runs them, so it needs Python 3.

## 15 Dec 2026

- Five public skills: aurora, easel, livery, oikos and ration.
- The release script refuses any folder that holds `PRIVATE.md`.
- Repository home set to arbx10/raicut-skills.

## 14 Dec 2026

- First build, with a release script and a leak scan.
