# From a Telegram update to a corrected document

[Overview](../README.md) · [Decisions](decisions.md) · [Security](security.md) · [Product & operations](operations.md)

A request to “send the latest version” sounds simple. The person may have two cases, the agent may have lost its session, and Telegram may have acknowledged only part of the last reply. I needed the system to answer three questions independently.

| Question | Authority |
| --- | --- |
| Which case can I open? | The account binding, current access, consent and selected case in PostgreSQL. |
| What can I use from the last turn? | The confirmed case history and available files. A matching agent session can supply additional working context. |
| Which parts actually reached Telegram? | The sender's receipts for each message, photo and document. |

![Request path with one agent, guide mode and a durable PostgreSQL record](../assets/architecture.svg)

## A turn in the service

**1. Identify the user.** A Starlette webhook verifies incoming updates. The router separates the operator's chat from user traffic. Each verified account gets a tenant-scoped application context. FastAPI handles the update within that scope. A user can have several cases. The [billing service](operations.md#monetization) keeps paid access decisions outside the agent.

**2. Commit the work.** Intake records the incoming event, ordered turn, job and outbox entry in one transaction. A duplicate update resolves to existing work. If a worker disappears, its claim can expire while the job and its position in the conversation survive.

**3. Schedule fairly.** The deployed worker handles one agent turn at a time. A local scheduler rotates among users and checks the oldest eligible work for each. An active claim on an earlier turn prevents a later correction from overtaking it. The scheduler rechecks access, availability and limits before running the job. Ingress, cancellation and health checks can still run while the agent is busy.

**4. Choose the path.** A guide request retrieves a versioned card, its references and available illustrations without starting a model. A personalized task uses one agent with the current case and a restricted set of tools. It can look up an official publication, inspect a page in a PDF, read a spreadsheet, select a verified screenshot or draft a document. The application controls which tools, sources and files are available.

**5. Commit a complete result.** The worker accepts the final output only after the agent signals completion. Application checks cover the text, proposed links and files. The result becomes a stored delivery plan with individual parts. A separate sender checks the intended recipient and current permissions again before dispatch.

**6. Reconcile delivery.** Acknowledgements are stored per part. If the Word file arrives but the follow-up message fails, the sender can skip the acknowledged file during recovery. The progress message can be removed once all required parts are confirmed. Failure to clean up that message cannot trigger another copy of the document.

## When a case resumes

A native session is a shortcut for the agent. I use the previous confirmed turn, its result fingerprint, the case and the current privacy scope to decide whether the shortcut is safe. A missing session, mismatched predecessor or changed configuration forces a rebuild from the current case record.

In a four-scenario prelaunch exercise, **seven of nine continuations** reused the agent session. The remaining two reconstructed context from PostgreSQL. Both paths have to support a correction.

In the [bank example](../evidence/bank-case.json), the first draft contains GEL 710. A later correction produces a new file with GEL 810. Switching to an unrelated request for a Georgian phrase leaves the bank case intact. Returning to it retrieves the corrected document. The user still decides whether to submit it.

## Failure boundaries

| Failure | Recovery decision |
| --- | --- |
| Worker stops after saving the final result | Recover the stored result and check receipts before scheduling more model work. |
| Agent stops while drafting | Keep the incomplete output out of the conversation. Offer a way to resume the request. |
| Telegram may have accepted a part before a timeout | Mark the outcome unknown. Blind retries could send the same part twice. |
| A user revokes access while work is queued | Recheck permission and reject stale work before it can reach the recipient. |
| A request refers to a superseded file | Resolve the selected case and revision before sending. A requested change goes through the editing path. |

## Where Redis fits

The broader backend includes an outbox publisher and Redis Streams consumer groups for distributed workers. The deployed service reads the PostgreSQL outbox locally and passes jobs to the same consumer. Running a separate stream for a single slot would add another recovery boundary. This setup trades parallel throughput for a smaller operational surface.

[Why these tradeoffs mattered](decisions.md) · [Queue and outage exercises](operations.md#when-the-service-goes-down)
