# Changelog

## Unreleased

- Five letter skills: lttr, lttr-business, lttr-formal, lttr-hr and lttr-personal. The `lttr` plugin installs all five.
- Five letter skills: lttr, lttr-business, lttr-formal, lttr-hr and lttr-personal. The `lttr` plugin installs all five.
- A line about Raj sits under "Made by" in the README. It comes from `about` in `credits.json`.
- The places notice now ends: This notice does not change the MIT licence. The zips in `dist/` are rebuilt.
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
