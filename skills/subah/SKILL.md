---
name: subah
description: Use for the user's morning triage or daily brief. Reads calendar, mail, meeting notes and pasted notes since the last run. Returns a short, counted brief in chat.
license: MIT
---

# Subah: morning triage

One runbook for a manual morning triage. Any scheduled brief that loads it follows it too. Output goes inline in chat. Tight lines for a phone. Options as tappable buttons.

## Data handling

- Client and employer data stays in the brief only. Never copy it into notes, pages, docs or files.
- Never quote customer IDs, account numbers, consent codes, credentials, tokens or booking references. Write "[client identifier]" instead.
- Client staff appear by name and role only. No phone numbers.

## Coverage window

- Default: everything since the last run's timestamp.
- A Monday run goes back to the previous Monday's timestamp.

## Sources, in order

1. Calendar: today's events. A 14-day sweep lists one-off events only. Skip recurring reminders.
2. Mail: inbox, then Sent.
3. Meeting notes: only the folders the user has named. Never read a folder marked personal unless asked.
4. Notes the user pastes.
5. Watchlist items carried from the previous run.

## Buckets, in priority order

needs-you, bounced-back, passed deadlines, risk, everything else.

## Output sections, fixed order

1. Calendar
2. Meeting prep
3. Risk items
4. Passed deadlines
5. Bounced-back
6. Needs action
7. General activity
8. Doubts: search gaps and ambiguities

Lead each section with counts. Every pending item carries elapsed days. Every time carries the user's time zone. Drop a section that nothing feeds. Keep the shape and the Doubts block.

When a scheduled brief loads this skill, the order in its own prompt wins.

## After the run

Carry the watchlist forward in the brief itself. Client data never goes into long-term notes.

## Your settings

Keep these in your private copy or in your assistant's memory. Never commit them to a public fork.

- Time zone
- Mail and calendar accounts
- Meeting note folders to read, and folders never to read
