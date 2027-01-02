# Add a skill

A skill is a folder with one working file, `SKILL.md`. A `README.md` and a `LICENSE` sit beside it.

## Start

1. Make a folder: `skills/<name>/`. Use lower case letters, digits and hyphens.
2. Add `SKILL.md`. Start it with this header:

```
---
name: <name>
description: <what it does, then when to use it>
license: MIT
---
```

Put the description in double quotes if it holds a colon.

3. Add a short `README.md` for people who read the folder on GitHub.
4. Copy the repo's `LICENSE` file into the folder. The release check asks for it.

## Write it

- Say what it does, when to use it and when not to.
- Say what it needs: tools, connectors and files.
- Give the steps, the output and the limits.
- Keep personal facts out. Put them in a "Your settings" list for private copies.
- Explain why each rule exists.

## List it

Add the skill in three places.

1. `README.md`, in a table. Link it as `(skills/<name>)`, with its zip.
2. `.claude-plugin/marketplace.json`, as a plugin entry of its own. Copy the description from `SKILL.md` word for word. A test compares them.
3. `tools/ship.txt`, one line for each file in the folder. The pack stops on a file that is not listed.

## Check it

```sh
sh tools/release.sh
```

It checks the header, the licence file and both listings. It stops when a listing names a skill that is not there. It runs the leak scan and rebuilds the zips. It stops on any link. It also stops on any file the scan cannot read in full. It skips only `.DS_Store` files and Python cache files. Then it runs the tests, one of which compares each zip with its source.
