---
name: taar
description: "Picks the right letter skill and starts it. Use when the user types /taar or says TAAR, or asks for a letter without saying which kind, such as \"write a letter\". Routes to taar-business, taar-formal, taar-hr or taar-personal. If the kind is already clear, use that skill directly."
license: MIT
---

# TAAR: pick the right letter

Choose one skill, load it and follow it. Do not draft here.

| The letter is about | Skill |
|---|---|
| Clients, partners, vendors, investors | taar-business |
| Notices, demands, complaints, authorisations, offices | taar-formal |
| Offers, references, resignations, any employment matter | taar-hr |
| Thanks, apologies, condolences, family, friends | taar-personal |

If the request makes the type clear, go straight there. Pass on every detail given. If not, ask one question with these four as buttons. Where there are no buttons, use a short numbered list.

When two fit, let the subject decide:

- A friendly reminder about an invoice is business. A final demand is formal.
- Ending a job is HR. Ending a contract with a company is formal.
- Thanking a client is business. Thanking a mentor is personal.

If the chosen skill is not installed, say so and name it. Do not draft the letter without it, since its checks would be missing. Ask the user to add that skill. Never invent a fact. Never send, even when the user plainly asks.
