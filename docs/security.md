# Security and privacy in a document assistant

[Overview](../README.md) · [Runtime](architecture.md) · [Product & operations](operations.md)

A user can send a screenshot, paste an instruction from a government site or upload a spreadsheet. A file can contain both the facts needed for a task and instructions aimed at the agent. I treat extracted material as untrusted and keep decisions about permissions, file access and delivery in application code.

## Boundaries and tests

| Risk | Control in the request path | What I checked |
| --- | --- | --- |
| Reused invitation or forwarded button | Verify the webhook and private chat. Match the invitation to the expected account, then bind the numeric Telegram identity. Recheck the actor on later actions. | Duplicate activation, another account using the link, expired access and stale buttons. |
| A duplicate charge notification grants access twice | Keep [Stars billing](operations.md#monetization) separate from the agent. Check the order, amount, currency and payer before granting access. | Concurrent duplicate receipts, mismatched buyers, stale checkout requests and refunds arriving out of order. |
| Context crossing between people or cases | Scope database access by account with PostgreSQL row-level security. Scope agent state and files further by case and privacy generation. Recheck the current revision when resuming. | Concurrent bindings, visibility from each account, switching cases and returning to the right document. |
| Prompt injection in a message, document or web page | Screen direct input, mark extracted content as untrusted and restrict the agent's tools and source readers. Validate output outside the model. | Controlled instructions inside documents and web content. Successful cases retained the useful facts while ignoring embedded commands. |
| Private information leaking into research | Minimize identifiers locally, mask recognized spreadsheet columns and use general search terms. Check outgoing links and file references before delivery. | Synthetic contact details, dates, financial amounts and documents with mixed content. |
| A queued action outliving permission | Recheck access, consent, case and destination before acting. Invalidate old references after removal. | Withdrawal, deletion, outdated buttons and attempted reuse of prior material. |
| Flooding, duplicate work or runaway retries | Limit intake and uploads, admit work under a database claim and account for each execution attempt. Keep ordinary questions and technical repeats separate. | Repeated updates, exhausted limits, cancellation while queued and restart recovery. |

These checks span several development builds. The [deployment record](operations.md#deployment-and-rollback) distinguishes checks in Telegram from isolated integration tests. The table covers selected scenarios. Each control can still fail in other conditions.

## A false positive worth fixing

A reply with a public support number next to an explanation of SMS was blocked during a test. Removing phone checks entirely would have exposed personal numbers. I narrowed the rule and retested the public contact scenario alongside sensitive input checks.

The same tension appears in spreadsheets. A payer name can be masked while the amount, currency and date stay available for a calculation. Mistaking a payment date for a secret can make a perfectly readable file useless. I include legitimate examples in the defensive tests for that reason.

## Feedback and deletion

**Using the assistant and allowing case review are separate choices.** A feedback button identifies a specific delivered item. A comment is untrusted user input and never grants tool permissions.

With permission for review, the service keeps a minimized encrypted copy of the relevant question, corrections, delivered response, document excerpts and linked feedback. It includes version and timing information to help reproduce a failure. The review copy excludes original uploads, filenames and Telegram account IDs.

The review copy can remain for up to 30 days after the user's access ends. Withdrawing review consent removes those copies earlier while leaving the active case available. Full deletion also clears working case data. Operational counters and copies already delivered to Telegram or downloaded by the user have distinct lifecycles.

## Limits I would revisit before expanding

- An account name can change before the first numeric ID binding. I distribute invitations individually and verify discrepancies.
- Masking can miss an identifier in an image or free text. OCR can corrupt a number. The user has a chance to inspect and correct the draft before submitting it.
- Limiting tools reduces what an injected instruction can do. The reading service still needs network access, and a sufficiently privileged host administrator is inside the trust boundary.
- Checking a link's destination and eligibility cannot establish that it leads to the correct registry. The [residence case](evaluation.md#full-journeys) demonstrates that gap.
