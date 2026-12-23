# Running Po Delu on Telegram

[Overview](../README.md) · [Architecture](architecture.md) · [Security](security.md) · [Evaluation](evaluation.md)

I own the product from the first message through billing, delivery and support. The question behind each decision is whether someone can make progress on a real administrative task from their phone.

## The first minute

When I tried asking for a short phrase, I had to work through two confirmations before I could use it. I reduced entry to one decision, moved the details behind **My data** and made case review optional.

Someone can start by sending a question or attaching a document. The service holds the text or a reference to the attachment while the user decides. Download starts only after consent. Refusing or letting the prompt expire clears the pending input.

People can stop a long task, switch cases and leave feedback on the specific reply or file that caused a problem. They keep control over signing, paying a tax or submitting an application. The assistant can help them prepare and check the material without entering their government account.

## Monetization

I implemented a **one-time access pass paid in Telegram Stars**. Administrative tasks can span several conversations while somebody waits for a bank or an employer. A time-limited pass lets a person return with new information without making another purchase for each correction. It does not renew automatically.

I separated payment processing from the assistant. The application checks the buyer, order and amount. Only a verified payment can grant paid access. A model response, an invoice or a successful pre-checkout alone cannot unlock it.

| What can go wrong | How the billing layer handles it |
| --- | --- |
| The same payment notification arrives twice. | Match the charge to the existing purchase and grant access only once. |
| A payment update goes missing during a restart. | Reconcile the order against Telegram's transaction history before changing access. |
| A refund arrives before the payment confirmation. | Preserve the refund record so the late confirmation cannot restore refunded access. |
| A refund request times out. | Keep its status unresolved for review and avoid sending it again blindly. |

I keep invitation access independent of purchases. The service can grant access by invitation without creating a sale. The billing integration tests exercise duplicate receipts, mismatched orders, refunds and recovery using simulated payment events.

## Deployment and rollback

I kept the public Telegram webhook stable and switched the internal route. The deployed service has its own PostgreSQL database. An isolated operator chat lets me check routing separately. I verified delivery in Telegram after the switch and kept a rollback path that preserves the service database.

I tested concurrent account binding and row-level isolation in a separate PostgreSQL environment. A queue exercise with simulated Telegram delivery checked that cancellation releases the pending request and other users receive their own answers. The [scheduler](architecture.md#a-turn-in-the-service) favors predictable recovery and ordered replies. Under load, queued users may wait longer.

## When the service goes down

The application pauses new agent work if it cannot confirm available capacity. It alerts the operator, preserves eligible requests and offers users a notification when the service returns.

An early design tied the recovery notification to a short-lived resume button. I separated the two. Someone can still learn that the service is back after their original question has expired.

I simulated an extended outage with restarts. Eligible accounts that opted in received a single notice each. Accounts that opted out or lost access received none. Resuming an older question required confirmation. After expiry, the user could reopen a case without automatically replaying the question.

The drill used a local executor and simulated delivery. A complete host or Telegram outage would require monitoring outside that failure domain.

## What I measure

| Product question | Signal | How I use it |
| --- | --- | --- |
| Where do people get stuck at entry? | Consent choices and first accepted questions | Identify friction before the first useful interaction. |
| How long does useful help take? | Time to first substantive delivery and to the last part | Exclude progress notices. Inspect stops and failures alongside typical waits. |
| Could the user pick up the case again? | Reopens, switches, corrections and returns | Check whether the next reply used the latest facts and document revision. |
| Did the person succeed? | Explicit statements, feedback and optional case review | Distinguish completion, waiting, blocked and unknown. Silence stays unknown. |
| What does each outcome cost to serve? | Execution attempts, retries and measured usage | Include failed attempts and keep gaps in usage records visible. |

## From a complaint to a regression case

I planted a mismatch in a synthetic exercise. The assistant said it had updated a payment amount, but the Word file still contained the old value. A review of the chat alone would have missed it.

With separate permission, a reviewer can see the relevant correction, the delivered text, a short document excerpt and feedback tied to that file. I checked that the mismatch could still be diagnosed after case access ended. [Retention and withdrawal](security.md#feedback-and-deletion) limit what stays available.

I can then reproduce the problem with invented details, fix the failing step and rerun the case through delivery. The resulting regression test can outlive the review copy.
