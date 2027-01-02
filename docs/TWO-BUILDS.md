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
A strict scan also stops on any link to a file or folder. It reads the link's name and target, and never follows it.
A strict scan skips files named `.DS_Store`, and names each one.
It does the same for `.pyc` files in a `__pycache__` folder.
Git ignores those files, and no zip holds one.

The scan flags mail addresses, phone numbers and card numbers.
It flags Aadhaar and PAN numbers, and US social security numbers with hyphens.
It flags UK National Insurance and driving licence numbers. It flags Singapore NRIC and FIN numbers too.
It knows no ID number from Canada or the EU, and no passport number.
Add your own ID numbers to the word list below, in each way you type them.
It also flags keys, passwords, long ids, private links and private paths.
It flags private network addresses, and street addresses that start with a house number.
It reads a mail address with a gap or a tag inside. A line end inside hides nothing. It also reads one spelt out in words.

Some private data still passes:

- A password shorter than the scan looks for. After a tight `=`, it needs five characters.
- In other forms a password needs six characters with a digit. With letters only, it needs 12 at the line end.
- A token or secret of under seven characters. So does one of letters only, with a gap after the `=`.
- A token made of plain lower case words and hyphens, or of digits only. Design tokens look the same.
- An id of 20 to 27 letters with no digit. So does any id shorter than 20 characters.
- An eight digit number where both halves end in 0. So does one that reads as a date, such as 25122026.
- A street with no house number. Close, Court, Place and Square count only before a stop, comma or line end.
- Text inside a picture, or text in a code such as base64.

Some harmless text is flagged:

- Any other eight digits alone. Port ranges, screen sizes and counts are examples.
- A sample password, or code that sets a password from a plain name.
- A phrase with a number and a road word. A made up address is one.

Reword that text, as no setting lets it pass.

It works by pattern, so it can miss things. Read your files too. Give it your own word list as well:

```sh
DENYLIST=/path/to/your/private/words.txt sh tools/release.sh
```

Keep that word list out of any public repository. It is private by nature.

Letter case never matters in that list. Accents do.

Your own name in the licence and credits files can match your list. Pass it as `ALLOW`, one text on each line.
A private word then passes only inside that text. Any other private word on the line still stops the scan.

Mark every private skill folder with a file named `PRIVATE.md`. The release script stops if any folder in the repo holds one.

## Why it is built this way

- Plain text lasts. A skill is one Markdown file with a short header.
- One source of truth. The method lives in the core, so a fix lands once.
- Private facts never sit beside public text. A leak then needs two mistakes, not one.
