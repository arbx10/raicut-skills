# RITI: scope

Read from the code on 25 Dec 2026. Update this file when the code changes.

## What it does and who uses it

- Ten open skills for daily work, for Claude and other agents.
- Subah runs a morning brief. Oikos, Tuli and Livery are blank rule templates.
- Ration keeps usage low. Five TAAR skills draft letters.
- Users: founders, managers and people who use Claude every day.

## Stack and hosting

- Each skill is one Markdown file. There is no app and no build step.
- Release tools use shell, `grep`, `zip` and Python 3.
- GitHub hosts the source and the ZIPs in `dist/`. No server runs.

## Data it stores

- The repo stores no user data.
- Subah reads your calendar, mail and notes through tools you connect.
- Subah saves nothing itself. Your assistant may keep what it reads.
- TAAR letters live in your chat, or in files you ask for.

## Logins, payments and outside APIs

- Logins: none here. Your assistant holds any calendar or mail sign-in.
- Payments: none.
- Outside APIs: none called by this repo.

## What worries us most

- Subah works beside private mail. A mistake could show private details in a brief.
- TAAR Formal and TAAR HR drafts can carry legal weight. They are not legal advice.
- The skills are instructions, so an assistant can still break a rule.
- Somebody may publish a filled-in template with private facts inside.

## What users should not touch

- ZIPs in `dist/`. `sh tools/release.sh` rebuilds them.
- The read-only and never-send rules inside Subah and TAAR.
- The credits block in the README. `tools/credits.py` writes it.
- This public copy, for private facts. Keep those in a private build.
