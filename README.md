# Incident Truth Engine

## What is this project?

Imagine you work in customer support and a customer writes:

> "My order ORD-1001 was delivered, and I requested a refund of ₹2,000. An agent told me my refund had been processed, but it still shows as pending and I haven't received the money."

To answer this, you have to open several systems: orders, payments, shipments, refunds and old support chats. Often these records **don't agree**. The order says "Delivered", the refund says "Pending", and an earlier agent said "processed". Who is right?

**Incident Truth Engine** is a tool that investigates a complaint like this. It collects the records, compares them, and writes an honest report that clearly separates:

- what the records **actually say** (facts)
- what the records **suggest** (guesses, called inferences)
- where the records **disagree** (conflicts)
- what we **can't know** from the data (unknowns)
- what a human should **check next** (recommendations)

The goal is not a convincing story. The goal is a report you can trust and trace back to real records.

> **Status: work in progress.** I'm building the no-AI foundation first. The AI parts come after it works. Nothing has been measured yet, so this README has no results.

## Why a normal chatbot isn't enough

A chatbot that answers questions about orders can easily say something wrong and sound sure about it. Real records have traps:

| What the record says | What it does NOT prove |
|---|---|
| Order status is "Delivered" | That the customer actually got the package |
| A delivery attempt failed | That the final delivery failed |
| Payment succeeded | That the item was delivered |
| No refund record exists | That no refund was ever attempted |
| An agent said "refund processed" | That a refund really happened |

The engine has to respect these gaps. It must never say "the customer is lying" or "the company is right" just because two records disagree.

## The main rules of this project

These rules are fixed, and every part of the system has to follow them.

1. **Synthetic data only.** All data is made up for this project. No real customer information is used.
2. **Python does the exact checks. AI does the thinking.** Anything plain Python can check reliably (IDs, dates, amounts, matching records, missing records) is done in Python. A language model is only used for things like planning, forming explanations and writing the final summary.
3. **Read-only.** The system can look at records. It can never issue a refund, change a record or contact a customer.
4. **Hidden answer keys.** Every test case has a correct answer stored separately. No model ever sees it. It is only used to grade the system.
5. **Facts are not conclusions.** A record is a fact about what the record says. It doesn't automatically prove something bigger.
6. **Every claim cites real record IDs.** The system checks that each cited ID exists, and also checks that the record really supports the claim. Inventing an ID is not allowed.
7. **"Not enough evidence" is a valid answer.** The system is never forced to guess.
8. **A human makes the final decision.** The system only recommends. It never approves or denies a refund and never calls a customer dishonest.
9. **Bounded investigation.** The AI investigation can run at most 3 rounds, then it must stop.
10. **Original data is never overwritten.** Bad values get flagged. They are never silently deleted, invented or replaced.
11. **Everything is traceable.** Important events are logged so we can explain what happened.
12. **Fallback if the AI fails.** If the model fails after a few retries, the system returns the rule-based report and clearly labels it as "produced without AI investigation". It never pretends an AI investigation succeeded.

## How it is designed

```
Complaint text
   → Complaint parser
   → Read-only record lookup tools
   → Cleaner and validator
   → Comparison of records (plain Python)
   → Rule-based baseline report
   → AI investigation
   → Final report
   → Event log (JSONL)
```

### The AI investigation: four roles, one shared case file

| Role | Job |
|---|---|
| **Planner** | Suggests competing explanations and decides what to check next. Treats explanations as guesses, not facts. |
| **Investigator** | Uses the read-only tools to fetch records and adds them to the case file. Avoids repeating lookups. |
| **Critic** | Challenges weak claims, looks for evidence against them, and spots conflicts that were missed. Must point to specific problems. |
| **Reporter** | Writes the final report from the case file, with valid citations and no new unsupported claims. |

All four share one **case file**. It holds the complaint, the evidence and where it came from, the competing explanations, the evidence for and against each, rejected explanations and why, open questions, the tool-call history, the current round, why the investigation stopped, and the report status.

The four roles describe the target design. At first they can be simple separate functions or separate model calls using the same model. I won't add a heavy framework unless it's clearly needed.

## What the final report will contain

1. The customer's claim
2. Key findings from the records, with record IDs
3. Conflicts between sources
4. Competing explanations that were considered
5. The best-supported explanation, only if the evidence justifies one
6. Rejected explanations and why
7. Confidence (High, Medium or Low) and the reason for it
8. Unknowns and unresolved questions
9. A recommended next action, checked against the support policy
10. The evidence references

Confidence is **not** just "how many records agree". Two records may repeat the same underlying information, so they don't count as two independent confirmations. The report also makes clear that a recommendation is a suggestion, not a verified real-world outcome.

## The data

All files are plain CSVs in the `data/` folder. Records link together through `order_id`.

| File | What it holds | Columns |
|---|---|---|
| `orders.csv` | What the order system says | order_id, customer_id, order_date, order_status, order_amount, currency |
| `payments.csv` | Payments and their status | payment_id, order_id, payment_date, payment_amount, payment_status, currency |
| `shipments.csv` | Delivery events (many per order) | shipment_event_id, order_id, event_date, shipment_status, notes |
| `refunds.csv` | Refund entries and status | refund_id, order_id, payment_id, refund_date, refund_amount, refund_status, currency |
| `support_history.csv` | What agents told the customer | support_message_id, order_id, message_date, agent_id, message_text |
| `policies.md` | Support policy rules | (placeholder for now) |

Clean data uses dates like `2026-09-24` and IDs like `ORD-1001`, `PAY-5001`, `REF-1968`. `payment_id` in `refunds.csv` is allowed to be blank on purpose, so the system can flag a refund with no payment reference.

**Allowed status values**

| Column | Allowed values |
|---|---|
| order_status | Pending, Shipped, Delivered, Cancelled |
| payment_status | Succeeded, Pending, Failed |
| shipment_status | Dispatched, In Transit, Delivery Attempt Failed, Delivered |
| refund_status | Pending, Processing, Completed, Rejected |

**Planned problems in the data (added later on purpose):** different ID formats, mixed date formats, missing records, duplicates, invalid values, conflicting statuses, wrong earlier support messages, and cases with too little evidence.

## Test cases

Each case has the data, a complaint, and a hidden answer key that explains what the evidence supports, what it does not prove, and which conclusions would be unjustified.

**Built so far**
- **Case 01:** a refund is Pending even though an agent said it was processed.

**Planned**
1. Refund pending despite an agent saying "processed" (Case 01 is the first of these)
2. A "Delivered" status that conflicts with other delivery evidence
3. Not enough evidence, so the right answer is "unresolved"
4. A data file that is missing or broken
5. The AI model fails or times out, so the system uses the baseline fallback
6. Two nearly identical complaints that need different conclusions because their records differ
7. One piece of evidence is changed and the case is re-run, to check the conclusion changes only when it should

## How I plan to measure it

I won't assume that more agents means better results. I'll add one piece at a time and measure what each one adds, always on the same test cases:

| Step | What it adds |
|---|---|
| A | Rule-based baseline (no AI) |
| B | A single LLM call |
| C | Investigator with tools and a case file |
| D | Critic |
| E | Planner |
| F | Reporter as a separate role |
| G | The complete four-role workflow |
