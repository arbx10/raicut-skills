---
name: livery
description: Use before any visual output for one of the user's brands. Routes to the right design system page and holds the brand rules. A blank template, so fill the routing table first.
license: MIT
---

# Livery: brand systems router

A router for your brands. Design tokens never live in this file. They live in one design system page per brand.

## Before any build

1. Identify the brand. If unclear, ask with buttons.
2. Read that brand's design system page. Never hardcode a hex, font or spacing from memory.
3. A status of "not yet created" in the table: stop and ask.
4. Photos, logos and clippings come from one image library.
5. Use other people's logos and photos only with permission.
6. With a shared core system: read the core first. Brand values override it. The core fills gaps.

## Routing table

| Brand | Design system page | Status |
|---|---|---|
| Brand A (default) | link | Live |
| Brand B | not yet created | Direction set, date |
| Core (shared) | not yet created | Brand A acts as the base meanwhile |

## Per brand

Write one short block per brand: what it inherits, main colour, fonts, logo rule, currency and wording rules. Older work keeps its system until the user says "rebuild".

## Marks

Follow your counsel's wording for TM and the registered symbol. Never guess a mark's status.

## Updating a system

Edit the design system page in place. Old versions stay in its history. Add a changelog line here and fix the table.

## Changelog

- Date: skill created.
