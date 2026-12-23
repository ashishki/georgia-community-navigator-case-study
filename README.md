# Po Delu (По делу) · Georgia Community Navigator

I built and launched a Telegram assistant that helps Russian speakers in Georgia register a business, prepare tax forms and navigate residence paperwork. It reads documents, explains the next step and picks up the same case when the facts change.

[Artem Shishkin](https://github.com/ashishki) · **Founder & Product Owner · Forward-deployed AI engineering**

[Closed Telegram pilot](docs/pilot.md) opened 20 December 2026 · 18 individual invitations · 7 days of access per activation

[Explore two guided examples in Russian](https://podelu-delta.vercel.app/#how) · [Architecture](docs/architecture.md) · [Decisions](docs/decisions.md) · [Security](docs/security.md) · [Evaluation](docs/evaluation.md)

## What happens when the bank changes a number?

In this synthetic test, a translator sends a photo of two payments and asks for an English letter to the bank. The bank revises one amount. After switching to a different task, the translator comes back and asks for *the latest version*.

![Bank case replay. The assistant drafts a Word letter from a photo, changes GEL 710 to GEL 810 while retaining USD 5,000 and both dates, then retrieves the corrected file after a case switch.](assets/bank-case.svg)

I checked the Word file itself. Only the second amount changed, from GEL 710 to GEL 810. The revised file and the copy sent on return had the same size and SHA-256 digest. [Inspect the synthetic case](evidence/bank-case.json) · [Run the checks locally](docs/evaluation.md#reproduce-the-checks)

## Why I built it

While getting work authorization and applying for a residence permit in Georgia, I kept running into a gap between finding a rule and knowing what to do on the screen in front of me.

I started with [an illustrated guide of 325 cards across eight topics](docs/evaluation.md#historical-guide-delivery-record). A reader could find the procedure, but a change in their dates or documents could change the next step. I built a conversational layer around the same sources, designed the Telegram flows, implemented the backend and operated the pilot rollout.

I used one question to judge the whole journey. **Could a newcomer take the next step without having to correct the assistant?**

## What I changed after testing

| What I saw | What I shipped |
| --- | --- |
| A person asking for one phrase faced two confirmations. | [One decision at entry](docs/pilot.md#the-first-minute), with the original question held while they decide. |
| Starting a fresh session repeated research. | [Resume a verified case](docs/decisions.md#when-to-resume-a-session). In a paired test, median follow-up delivery fell from **83.1 to 47.3 seconds** across ten follow-ups. |
| An interruption exposed a provisional calculation. | [A completion check](docs/decisions.md#an-interrupted-calculation) before any draft can enter the delivery history. |

In [two rounds of simulated user testing](docs/evaluation.md#full-journeys), all eight everyday scenarios passed the full journey twice. One of two longer residence cases failed on repeat because a link opened the wrong registry. I track [participant outcomes](docs/pilot.md#what-i-measure) separately from these tests.

## How it runs

![The pilot verifies access, selects the current case, runs the guide or a single agent, validates the result and records delivery receipts in PostgreSQL.](assets/architecture.svg)

**Pilot stack** · Python · FastAPI · PostgreSQL · Telegram Bot API

[Follow a request through the runtime](docs/architecture.md) · [Review a simulated 13-hour outage](docs/pilot.md#when-the-service-goes-down) · [See where the assistant fell short](docs/evaluation.md#full-journeys)

This public case study includes selected engineering records and synthetic examples. Application code and participant data stay private.
