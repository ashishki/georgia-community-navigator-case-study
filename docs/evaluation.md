# Evaluating a case from first question to delivery

[Overview](../README.md) · [Decisions](decisions.md) · [Pilot measurement plan](pilot.md#what-i-measure)

I score three things separately. Did the system keep the right state? Did the intended chat receive the right material? Could someone follow it without supplying expertise the assistant lacked?

The December comparisons below used synthetic situations. The agent ran against real tools, while a test transport recorded Telegram requests and acknowledged delivery. Separate fault drills used simulated failures. Only the [deployment record](pilot.md#operating-the-rollout) describes live pilot infrastructure. None of these scores measures adoption or completion by pilot participants.

## Full journeys

I used two criteria so that a helpful last reply could not hide a bad step earlier in the conversation.

- **Usable outcome.** Both reviewers agreed that the person solved the available part of the task or reached a justified wait for an external decision. A critical error invalidated the result.
- **Full journey.** Every step also had to pass factual review without a major usability issue. This included checking delivered files and whether a knowledgeable participant had to rescue the conversation.

In the owner acceptance exercise, independent AI agents played the participants and reviewed subject matter and usability. The first and repeat runs used the same application build, model configuration and knowledge base.

| Scenario set | First run | Repeat |
| --- | ---: | ---: |
| Everyday tasks with a usable outcome | 8/8 | 8/8 |
| Everyday tasks passing the full journey | 8/8 | 8/8 |
| Work authorization and residence cases with a usable outcome | 2/2 | 2/2 |
| Work authorization and residence cases passing the full journey | 2/2 | 1/2 |

The repeat exposed a concrete failure. A photographer in Batumi received a link to the wrong registry while checking an extract. The case still reached a simulated filing receipt, but I removed its full-journey pass. A working link can still lead a person to the wrong service.

The first run also included five additional tasks outside the repeated set. Four passed the full journey. The fifth lacked a confirmed accounting detail and ended with a conditional answer. The repeat covered the ten shared tasks only.

## Prelaunch exercise

On 19 December I ran four shorter scenarios on one prelaunch build. The test transport confirmed all 14 responses. Median time to complete delivery was **40.7 seconds**, with individual waits from **16.7 to 193.5 seconds**. Fourteen deliveries do not establish fourteen correct answers.

| Scenario | What the delivered material showed |
| --- | --- |
| Starting a business | The assistant challenged the requested tax status for the stated activity. One reference led to an older amendment. |
| Filing a first declaration | The form and two screenshots arrived. The assistant chose a field before checking how the receipt was issued. A separate two-turn recheck after the fix confirmed that it asked for the receipt type. |
| Moving from work authorization to residence | The assistant identified what to ask the employer. The case remained open pending a detail about entry into Georgia. |
| Correcting a bank letter | A Word document preserved both dates and USD 5,000, changed GEL 710 to GEL 810, and matched the corrected version when requested after a case switch. |

I kept the original field-selection error in this assessment. The targeted recheck and the later deployment checks covered different questions.

## Whole-conversation wait

A separate paired comparison on 17 December tested five workflows, each with identical incoming prompts. The candidate included changes to session setup and exact repeats. Each version kept its own conversation history. I counted waiting through the last part of each response, including navigation and recovery. Reading and typing time were outside the timer.

| Workflow | Baseline | Candidate |
| --- | ---: | ---: |
| Business registration and illustrated guidance | 153.00 s | 327.91 s |
| First declaration and a correction | 218.58 s | 126.72 s |
| Work and residence documents | 207.07 s | 155.15 s |
| Phrase, letter, edit and return | 140.37 s | 126.41 s |
| Request at a service counter | 50.24 s | 47.55 s |
| **Total from unrounded observations** | **769.25 s** | **783.73 s** |

One interruption made the registration path much slower. I kept it in the total because it is part of the wait a user would experience. The [session comparison](decisions.md#when-to-resume-a-session) was a different experiment with a different endpoint.

## Reproduce the checks

From the root of this public repository, run the following with Python 3.9 or newer. The script uses the standard library and runs offline.

```bash
python3 evidence/check.py
```

- [Paired observations](../evidence/session-pairs.csv) contain one row per matched turn. The script excludes the two first turns from the follow-up median and counts web events across all turns. The cases have three and nine turns, so the longer case contributes eight of the ten follow-ups.
- [Bank case](../evidence/bank-case.json) contains English summaries and recorded file metadata from the synthetic test. The script checks the exact text change, the intervening case switch and the digest, size and text recorded on return.

The script checks the published records. It cannot regenerate the original Word files or rerun the private application.

## Recorded conversation

This earlier example shows why asking one more question matters. A bank debit and a tax credit differed by a fee. The assistant waited for the credited amount before calculating the outstanding balance.

<p>
  <img src="../assets/demo-question.png" width="260" alt="The user asks whether to pay the whole October tax bill. The assistant asks how much the Revenue Service credited.">
  <img src="../assets/demo-follow-up.png" width="260" alt="The user confirms GEL 150 was credited and GEL 10 was a bank fee.">
  <img src="../assets/demo-result.png" width="260" alt="The assistant gives the remaining balance of GEL 82, using the original assessment and the confirmed credit.">
</p>

English summaries of two recorded replies with synthetic inputs, 19 November 2026. These were the two useful replies in an eight-turn run. One more turn returned a service message, and five had no recorded reply.

<details>
<summary>Original Russian transcript</summary>

**User**

> Мне пришло начисление 232 лари за октябрь по малому бизнесу. В банке вижу списание 160 лари за этот налог, а в личном кабинете налоговой ещё не смотрела. Платить сегодня все 232 или только разницу?

**Assistant**

> За месяц начислено 232 лари. Банк списал 160 лари, но по банковской выписке ещё нельзя определить доплату. Какая сумма из этого платежа зачислена в бюджет по этому начислению в вашей лицевой карточке RS?

**User**

> Вошла в кабинет. В карточке за октябрь налог 232 лари, из тех 160 лари туда зачислены 150, ещё 10 была банковская комиссия. Зачётов и старых долгов нет. Сколько осталось доплатить за октябрь?

**Assistant**

> За этот месяц осталось доплатить 82 лари. За месяц начислено 232 лари. В бюджет уже зачислено 150 лари. Сумма зачётов за месяц — 0 лари.

</details>

## Historical guide delivery record

In October 2026, the illustrated guide contained **325 cards across eight topics**. An operator confirmed 48 selected cards and covered all 58 original illustrations, including one inside a PDF. This was a delivery and self-assessment exercise. It did not evaluate every card or measure independent human usability.

[Original guide record](../evidence/guide-acceptance-summary.json) · [Back to Po Delu](../README.md)
