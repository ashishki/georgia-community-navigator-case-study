# Po Delu · Georgia Community Navigator

**Live on Telegram** · [Telegram Stars monetization](docs/operations.md#monetization) · [Product walkthrough](docs/evaluation.md#recorded-conversation)

I built and operate Po Delu, a Telegram assistant for Russian speakers in Georgia. It helps people register a business, prepare tax forms and work through residence paperwork. A person can send a photo, get a document ready to review and come back to the same case when the facts change.

[Artem Shishkin](https://github.com/ashishki) · **Founder & Product Owner · Forward-deployed AI engineering**

[Architecture](docs/architecture.md) · [Product & operations](docs/operations.md) · [Engineering decisions](docs/decisions.md) · [Security](docs/security.md) · [Evaluation](docs/evaluation.md)

## What happens when the bank changes a number?

A translator sends a photo of two payments and needs an English letter for the bank. The bank corrects one amount. After switching to another task, the translator returns and asks for *the latest version*.

![A synthetic bank case. The assistant drafts a Word letter from a photo, changes GEL 710 to GEL 810 while retaining USD 5,000 and both dates, then retrieves the corrected file after a case switch.](assets/bank-case.svg)

In this synthetic replay, I checked the Word document itself. Only the requested amount changed. The copy delivered after the switch matched the revised file in both size and SHA-256 digest. [Inspect the record](evidence/bank-case.json) · [Run the checks locally](docs/evaluation.md#reproduce-the-checks)

## Why I built it

While getting work authorization and applying for a residence permit in Georgia, I kept running into a gap between finding a rule and knowing what to do on the screen in front of me.

I started with an [illustrated guide](docs/evaluation.md#historical-guide-delivery-record). It could explain a standard procedure. It couldn't tell me how a new letter from an employer changed my next step. I built a conversational assistant around those sources, designed the Telegram experience and took the backend into production.

My acceptance question was simple. **Could a newcomer take the next step without having to correct the assistant?**

## How the product works

| Product decision | How I implemented it |
| --- | --- |
| Let people start with their problem. | [Keep the first question](docs/operations.md#the-first-minute) while the user reviews consent, so they can pick up where they left off. |
| Charge for a period of access. | I built a [one-time pass with Telegram Stars](docs/operations.md#monetization), including checkout, payment verification, access expiry and refunds. |
| Make corrections stick. | [Resume a verified case](docs/decisions.md#when-to-resume-a-session) or rebuild it from the messages and files Telegram acknowledged. |
| Keep unfinished calculations out of the chat. | [Require a completed answer](docs/decisions.md#an-interrupted-calculation) before sending a result. Show a progress update while the assistant works. |

## Inside the service

![The service verifies access, selects the current case, runs the guide or a single agent, validates the result and records delivery receipts in PostgreSQL.](assets/architecture.svg)

**Stack** · Python · FastAPI · PostgreSQL · Telegram Bot API

[Trace a request](docs/architecture.md) · [Review an outage drill](docs/operations.md#when-the-service-goes-down) · [Explore the experiments](docs/evaluation.md#full-journeys) · [Try the guided examples in Russian](https://podelu-delta.vercel.app/#how)

The public examples use synthetic data. Application code, user records and commercial figures stay private.
