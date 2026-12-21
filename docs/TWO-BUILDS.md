# Two builds: a public core and a private layer

Every skill here ships as a public core. It holds the method and nothing personal.

You can run a second, private build of the same skill. It is the core plus your own layer.

## What goes where

| Public core (this repo) | Private layer (never pushed) |
|---|---|
| Steps, checks and hard stops | Your name, phone, mail and handles |
| Site patterns that are public | Budgets, addresses and home areas |
| Output shapes | Accounts, sheet and folder ids |
| Rules that keep people safe | People, clients, employers and deals |

## How to keep a private build

1. Copy a skill folder to a private place. A private repository or a local folder both work.
2. Fill the "Your settings" block in your copy. Or keep those facts in your assistant's memory.
3. Install your private copy in your own assistant.
4. Pull core changes from this repo when they land. Your settings block stays yours.

## Before you publish a fork

Run `sh tools/release.sh`. It rebuilds the zips and runs the leak scan.

The scan flags mail addresses, phone numbers, long ids and private links. Give it your own word list too:

```sh
DENYLIST=/path/to/your/private/words.txt sh tools/release.sh
```

Keep that word list out of any public repository. It is private by nature.

Your own name in the licence file can match your list. Pass that one line as `ALLOW` to let it through.

Mark every private skill folder with a file named `PRIVATE.md`. The release script refuses any folder that holds one.

## Why it is built this way

- Plain text lasts. A skill is one Markdown file with a short header.
- One source of truth. The method lives in the core, so a fix lands once.
- Private facts never sit beside public text. A leak then needs two mistakes, not one.
