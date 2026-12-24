# RITI

> Made for India, the USA, the UK, the EU, Singapore and Canada only. We do not offer it for use in any other place. We do not offer it for use in Quebec. This notice does not change the MIT licence.

Open skills for Claude and for any agent that reads the SKILL.md format. Free and open source, under the MIT licence.

Each skill is one folder. The skill itself is one plain-text file, `SKILL.md`. No build step. No dependencies. No tracking.

## Who it is for

- People who use Claude every day and want the same results each time.
- Founders and managers who want a morning brief, house rules, deck rules and letters.
- Anyone who wants a blank template to fill with their own rules.

## Skills

### Inbox and records

| Skill | What it does | Download |
|---|---|---|
| [subah](skills/subah) | Runs a counted morning triage across calendar, mail and notes. | [zip](dist/subah.zip) |

### House rules and templates

| Skill | What it does | Download |
|---|---|---|
| [oikos](skills/oikos) | A blank house-rules template with a pre-ship check. | [zip](dist/oikos.zip) |
| [tuli](skills/tuli) | A blank rule set for pitch decks: shapes, gates and checks. | [zip](dist/tuli.zip) |
| [livery](skills/livery) | A blank router for your brand design systems. | [zip](dist/livery.zip) |
| [ration](skills/ration) | A low usage mode: one pass, no agents, short replies. | [zip](dist/ration.zip) |

### Letters

| Skill | What it does | Download |
|---|---|---|
| [taar](skills/taar) | Picks the right letter skill. Needs the four below. | [zip](dist/taar.zip) |
| [taar-business](skills/taar-business) | Letters to clients, partners, vendors and investors. | [zip](dist/taar-business.zip) |
| [taar-formal](skills/taar-formal) | Notices, demands, complaints and authorisations. Not legal advice. | [zip](dist/taar-formal.zip) |
| [taar-hr](skills/taar-hr) | Offers, references, resignations and other work letters. | [zip](dist/taar-hr.zip) |
| [taar-personal](skills/taar-personal) | Thanks, apologies, condolences and invitations. | [zip](dist/taar-personal.zip) |

## Install

**Claude apps (claude.ai and Claude Desktop).**

1. Download a zip from the table.
2. Open Plugins in the sidebar. Select Add, then Upload plugin.
3. Choose the zip. The skill then shows in your plugins list.

**Claude Code.** Install any skill in one step. This needs a current Claude Code release.

```
/plugin install subah --marketplace arbx10/raicut-skills
/plugin install tuli --marketplace arbx10/raicut-skills
/plugin install livery --marketplace arbx10/raicut-skills
/plugin install oikos --marketplace arbx10/raicut-skills
/plugin install ration --marketplace arbx10/raicut-skills
/plugin install taar --marketplace arbx10/raicut-skills
```

The `taar` line installs all five letter skills at once. Install `taar`, or single letter skills, not both.

On an older version, add the marketplace first:

```sh
claude plugin marketplace add arbx10/raicut-skills
claude plugin install subah@riti
```

Added the old `raicut` marketplace before? Run `claude plugin marketplace remove raicut` first.

**Any other agent.** Copy a skill folder into your agent's skills directory.

## Quick start

1. Install oikos and fill in its blank rules with your own.
2. Install subah. Then ask: "Run my morning triage."
3. Say "low usage" on a busy day. Ration then keeps replies short.
4. Install taar. Then say: "Write a letter to thank a client."

The templates (oikos, tuli and livery) ship with example rules. Oikos and tuli follow them until you replace them.

## Fork it

1. Fork this repository on GitHub.
2. Change the skills, or add your own with [docs/ADD-A-SKILL.md](docs/ADD-A-SKILL.md).
3. Keep personal facts in a private build. See [docs/TWO-BUILDS.md](docs/TWO-BUILDS.md).
4. Run `sh tools/release.sh` before you push. It runs the leak scan, rebuilds the zips, then runs the tests. It stops on any file the scan cannot read in full. It skips only `.DS_Store` files and Python cache files.

## Two builds

The text here is the public core. It holds the method and nothing personal.

Keep your own names, budgets and accounts in a private layer. See [docs/TWO-BUILDS.md](docs/TWO-BUILDS.md).

## Built to last

- Plain text. A skill is one Markdown file with a short header.
- One file per skill. Read it in any editor, on any machine.
- The release script needs only `sh`, `grep`, `zip` and Python 3.

## Limits

These skills guide an assistant. They are not legal, tax or financial advice.

A skill is a set of written instructions. An assistant can still get things wrong. Check its work before you rely on it or send it.

Not affiliated with, endorsed by or sponsored by Anthropic. Claude is a trade mark of Anthropic.

Subah reads your own calendar, mail and notes, through tools you connect. It stores nothing itself. Your assistant may keep what it reads.

## Sister repo

[RANG](https://github.com/arbx10/ffs) holds three open skills: FDS, HEX and TTKL.
HEX casts a full design system from a name and one colour. It checks a fixed list of colour pairs for contrast.

## Contributing

Fixes and new skills are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

Please read the [code of conduct](CODE_OF_CONDUCT.md). Report security problems as [SECURITY.md](SECURITY.md) says.

<!-- credits:start (made by tools/credits.py from credits.json, do not edit) -->
## Credits

Made by Raj Basu (Aparajit Basu).

Raj is a pretty weird and goofy guy. Raj keeps trying different things: daydreaming, design, business and building silly little things. Raj keeps having good luck.

- Contact: DM Raj on LinkedIn: <https://www.linkedin.com/in/rajbasu>

Free and open source, under the MIT licence. See [CREDITS.md](CREDITS.md).

Made for India, the USA, the UK, the EU, Singapore and Canada only. We do not offer it for use in any other place. We do not offer it for use in Quebec. This notice does not change the MIT licence.
<!-- credits:end -->

## Licence

MIT. Free and open source. Copyright (c) 2026 Aparajit Basu. See [LICENSE](LICENSE).

Third-party notes are in [NOTICE.md](NOTICE.md). Changes are in [CHANGELOG.md](CHANGELOG.md).
