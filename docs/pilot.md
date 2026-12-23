# Taking Po Delu into a closed Telegram pilot

[Overview](../README.md) · [Architecture](architecture.md) · [Security](security.md) · [Evaluation](evaluation.md)

**Launch record · 20 December 2026.** I opened 18 individual invitations on the live Telegram bot. Access runs for seven days from each person's first activation. Invitations are distributed individually. The release check showed no participant activations yet. This is a snapshot at launch. The outcomes below are engineering observations and a plan for measuring use.

## What I wanted to learn

The illustrated guide answered “where is the form?” My own experience applying for work and residence documents exposed a harder question. After a person receives a new letter or discovers a mistake, can they get back to the right step without starting over?

I designed the pilot around ordinary tasks. A first-time business owner can ask what to do next. A translator can request a bank letter from a photo. A worker can return with an employer's response. People choose their own task and can leave feedback on a specific message, photo or document.

I kept signing, paying and submitting applications in the user's hands. That made it practical to test preparation, interpretation and follow-up without access to a person's government account.

## The first minute

In my own Telegram test, I liked the progress updates but found the opening too bureaucratic. An earlier recorded flow made someone requesting a single phrase work through two confirmations and 1,276 characters before reaching the task.

I reduced entry to one decision, moved details behind **My data** and made conversation review optional. If a question or attachment arrives first, the app holds the question or a reference to the attachment for up to 15 minutes. The file is downloaded only after consent. A refusal or timeout clears the pending input.

The chat supports text, photos, documents and buttons for stopping work, reopening cases and giving feedback. While speech recognition was unavailable at launch, voice messages prompted an immediate text alternative. The fallback kept the rest of the service usable.

## Operating the rollout

I kept the public Telegram webhook stable and switched the internal route. The pilot runs in its own service with a separate PostgreSQL database. The existing owner's chat follows its previous route. I checked the new route after switching and kept a path back to the prior service without overwriting the pilot database.

| Check | Observed result | Scope |
| --- | --- | --- |
| Live route and delivery | Verified the route and received two service messages in the owner's Telegram chat. | Real deployment, owner account only |
| Invitation binding | 20 concurrent attempts produced 18 separate participant bindings. Each participant context saw its own row. | Isolated PostgreSQL test |
| Queue and stop | Three simulated participants submitted work. One cancelled without using a question. The other two received distinct answers. | One live execution slot, simulated Telegram |

I set a seven-day allowance of 24 questions per participant and accounted for technical retries separately. Earlier work and residence scenarios had taken up to 15 turns. A five-question daily limit would have cut a long session short. A single execution slot still means people may wait. The activation test says little about throughput under sustained load.

## When the service goes down

The application pauses new agent work when capacity or availability cannot be established. It alerts the operator, preserves eligible requests and offers an update when service returns. A participant can opt into that notification separately.

An early design tied the notification to a resume button that expired after 12 hours. I separated the two. A person can still learn that service is back even if the old request has expired.

I simulated **13 hours of downtime and two restarts** with four test accounts. Both eligible accounts received one recovery notice each. The account that opted out and the account that lost access received none. An older saved question required confirmation before resuming. After expiry, the user could reopen their cases without automatically replaying the question.

The drill used a local executor and a simulated transport. A complete host or Telegram outage would require monitoring outside that failure domain.

## What I measure

The unit I care about is a case. The participant, the delivery system and the reviewer can each tell me something different about it.

| Product question | Signal | How I use it |
| --- | --- | --- |
| Does entry get in the way? | Activations, consent choices and first accepted questions | Find friction before the first request. A manual invitation does not provide a read receipt. |
| How long until useful help? | Time to first substantive delivery and to the last part, with stops and failures retained separately | A progress notice does not count as help. Review slow or incomplete turns alongside typical timings. |
| Can someone pick up a case again? | Reopens, switches, follow-up messages and activity on another day | Inspect whether a return moved the case forward or repeated an unresolved question. |
| Did the person succeed? | Explicit user statements, linked feedback and optional case review | Distinguish completion, waiting on someone else, blocked and unknown. Keep silence in the unknown group. |
| Where does the work go? | Starts, retries, measured usage and missing receipts | Compare resources spent on useful outcomes and failures. Preserve unknown usage as unknown. |

### From a complaint to a regression case

I planted a mismatch in a synthetic exercise. The chat said an amount had changed to **GEL 1,900**. The Word file still said **GEL 1,800**. A review of the chat alone would have missed it.

With separate permission, a reviewer can see the relevant correction, the delivered text, a short document excerpt and the feedback tied to that file. I verified that the mismatch was still diagnosable after access ended. [Retention and withdrawal](security.md#feedback-and-deletion) limit what stays available.

My next step for a reported defect is to reproduce it with invented details, fix the failing step and rerun the case through delivery. That gives me a regression example I can keep after the research copy expires.
