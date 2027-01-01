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
2. Fill the blanks in your copy. Fill the "Your settings" block too, where there is one. Or keep those facts in your assistant's memory.
3. Install your private copy in your own assistant.
4. Pull core changes from this repo when they land. Your settings block stays yours.

## Before you publish a fork

Run `sh tools/release.sh`. It rebuilds the zips and runs the leak scan.
It stops on any file the scan cannot read in full. A picture is one such file.
The scan alone only lists such files. Set `STRICT=1` to make it stop on them too.
A strict scan skips files named `.DS_Store`, and names each one.
It does the same for `.pyc` files in a `__pycache__` folder.
Git ignores those files, and no zip holds one.

The scan flags mail addresses, phone numbers and card numbers.
It flags Aadhaar numbers, PAN numbers in capitals, and US social security numbers with hyphens.
It knows no ID number from Canada, the UK, the EU or Singapore.
Add your own ID numbers to the word list below, in each way you type them.
It also flags keys, long ids, private links and private paths.
It works by pattern, so it can miss things. Read your files too. Give it your own word list as well:

```sh
DENYLIST=/path/to/your/private/words.txt sh tools/release.sh
```

Keep that word list out of any public repository. It is private by nature.

Your own name in the licence and credits files can match your list. Pass it as `ALLOW` to let those lines through.

Mark every private skill folder with a file named `PRIVATE.md`. The release script refuses any folder that holds one.

## Why it is built this way

- Plain text lasts. A skill is one Markdown file with a short header.
- One source of truth. The method lives in the core, so a fix lands once.
- Private facts never sit beside public text. A leak then needs two mistakes, not one.
