# Decisions that changed the product

[Overview](../README.md) · [Architecture](architecture.md) · [Evaluation](evaluation.md)

## An interrupted calculation

In a recorded turnover calculation, the agent wrote **GEL 108,500** while working. It later excluded a payment outside the requested window and finished at **GEL 100,000**. A normal run looked fine.

I replayed the same trace with a cut immediately after the first number. The old recovery code sent the provisional amount and carried it into the next turn. A user could have acted on a calculation the assistant itself was about to change.

I moved the point at which a result becomes eligible for delivery. The worker now requires a completed turn and a final message before it accepts the text, notes or files. While waiting, the user sees a separate progress update and can stop the task.

| Same synthetic trace | What the test recipient got |
| --- | --- |
| Interrupted mid-calculation, before the fix | The provisional GEL 108,500 |
| Interrupted at the same point, after the fix | An interruption message and a way to continue |
| Completed normally, or interrupted after completion | A single final answer with GEL 100,000 for the date in question |

The tradeoff is that the user sometimes waits longer. I accepted that delay because the earlier behavior could change a payment decision. This replay tests the delivery contract. Correctness of the calculation needs its own review.

## When to resume a session

My first approach reconstructed the task on every turn. That made each run self-contained, but even a small correction could send the agent back through the same research.

I compared fresh and resumed sessions using the same model, tools, instructions and prompts. Two synthetic cases produced 12 paired turns. I kept the first turn of each case separate because neither had a prior session to resume.

| Measure | Fresh | Resumed |
| --- | ---: | ---: |
| Median time to first delivery, 10 follow-ups | 83.1 s | 47.3 s |
| Recorded web events, all 12 turns | 63 | 18 |
| Turns passing subject review | 11/12 | 11/12 |

Session reuse was faster on eight follow-ups. Both versions also missed a condition in the same long case. I kept reuse conditional on [reconciling the session with confirmed delivery](architecture.md#when-a-case-resumes) and continued to evaluate content separately.

[Paired observations](../evidence/session-pairs.csv) · [Reproduce the calculation](evaluation.md#reproduce-the-checks)

## Where extra reasoning helped

I tried a higher reasoning setting on three two-turn tasks. The reviewer scored the delivered material before learning which setting produced it. One hiring scenario improved. In the second task both settings gave the same incorrect payment instruction. Both passed the third.

The stronger answer had also found different source material, so this comparison could not isolate the effect of reasoning alone. I kept the lighter default and focused on what evidence the agent saw before recommending action.

A later test exposed a more useful intervention. The assistant selected a field on a declaration before learning what kind of receipt the business issued. I changed the guidance to ask for the missing fact when it changes the next action. A two-turn recheck exercised the question and the subsequent field selection. The original failure stays in the [evaluation record](evaluation.md#prelaunch-exercise).

## When the model can sit out

“Send that file again” and “send it with the corrected amount” require different work. The first can reuse a confirmed item if the request identifies it unambiguously and the participant still has access. The second requires a revision. A matching phrase from another case is never sufficient authority to resend a file.

I tested the distinction in five paired conversations. In one exact document repeat, final delivery went from **20.79 s to 1.89 s**. One exact phrase repeat went from **15.94 s to 4.60 s**. Both repeats in the candidate used zero new model starts.

Four conversations were faster, yet the total wait **increased from 769.25 s to 783.73 s**. An interrupted request and its recovery outweighed the gains. I kept the repeat shortcut and added whole-conversation wait to the review alongside individual timings.

[Timing by conversation and experiment limits](evaluation.md#whole-conversation-wait)
