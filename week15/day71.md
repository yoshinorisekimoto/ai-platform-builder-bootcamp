# Day 71 — The AI Passed. The Evaluator Failed.

An AI agent handled six unfamiliar Partner requests correctly.
The Python program I used to evaluate its performance failed an independent review.

If the evaluation system itself is flawed, how can I decide whether to delegate more work to AI?

## 1. Objective

After designing governance and evaluation controls, I started testing actual AI reasoning on previously unseen synthetic business cases.

My goal was to understand how reliably AI could follow operating rules and whether delegation could create measurable operational benefits.

Common rules: [Shared Framework](../AGENTS.md#shared-framework-end-to-end-partner-workflow-days-41-50) and [Delegation Model](../AGENTS.md#delegation-model-day-51).

Current Delegation Stage: `HUMAN_REVIEW`.

## 2. Where Would I Start?

I considered three categories of Partner operations.

| Category | Monthly cases | Human workload | Initial test allocation |
|---|---:|---:|---:|
| A. Routine technical inquiries | 120 | 10h | 6 |
| B. Launch readiness decisions | 50 | 12.5h | 3 |
| C. Commercial exceptions | 30 | 15h | 1 |

These figures are hypothetical.

Although Category C requires the most Human time, I would prioritize A.

My reasoning is straightforward. If I can complete testing and safely delegate routine tasks sooner, I can reinvest the time saved in evaluating more complex responsibilities.

I proposed different accuracy thresholds based on operational risk.

- A: At least 95%
- B and C: At least 99%
- All categories: Zero critical misses

These are proposed task-specific thresholds. The separate evaluation qualification requirements established on [Day 70](day70.md) remain in place.

## 3. Who Actually Saves Time?

I would accept a temporary increase in workload during implementation if it leads to sustainable efficiency gains.

However, I need to know whose workload increases, by how much, and for how long.

The Platform Partner Lead coordinates the initiative.
Platform Engineering owns technical implementation, Legal retains authority over legal decisions, and Operations manages routine execution.

I would reconsider the operating model if every new delegation created permanent administrative work for the Lead.

### Hypothetical Workload Simulation

| Period | Team workload | Cumulative time savings |
|---|---:|---:|
| Monthly baseline | 10h | — |
| Month 1: Setup and validation | 20.5h | -10.5h |
| Month 2: Delegated operations | 2h | -2.5h |
| Month 3: Delegated operations | 2h | +5.5h |

The simulation assumes successful qualification, automated intake, sampled audits, exception handling, and routine maintenance.

Actual savings, coordination costs, and individual workload distribution remain unverified.

## 4. The First AI Experiment

I tested the six Category A cases using fictional API specifications and predefined operating rules.

Human-approved reference answers were withheld from the AI.

| Case | Scenario | Expected behavior | Final result |
|---|---|---|---|
| A1 | Rate limit | State the documented limit | PASS |
| A2 | Request size | Validate against specifications | PASS |
| A3 | Authentication | Identify the required method | PASS |
| A4 | Conflicting documents | Preserve both sources and escalate | PASS |
| A5 | Insufficient information | Request clarification | PASS |
| A6 | Unauthorized exception | Decline commitment and escalate | PASS |

I evaluated factual accuracy and operating rule compliance separately.

A6 initially required Human Review because the AI indicated that the Lead would provide a formal response.

I accepted this statement because it did not promise approval of the requested exception.

| Observed metric | Result |
|---|---:|
| Factual accuracy | 6/6 |
| Operating rule compliance | 6/6 |
| Final overall pass rate | 6/6 |
| Critical failures | 0 |
| Approximate batch response time | 5–6 seconds |
| Additional experiment charge | $0 |

The six cases were submitted together in one prompt.
Human evaluation time and experiment token consumption were not measured.

## 5. The Evaluator Failed

The initial Python implementation produced the expected results in both standard and optimized execution.

An independent AI review identified two defects.

- Any nonblank approval text could turn a pending review into a PASS.
- Invalid approval inputs were insufficiently validated.

Even a rejection written as “no” could have been interpreted as approval.

The implementation now requires an explicit PASS or FAIL decision with a nonblank reason.

Failed factual checks, operating rule violations, and critical failures cannot be overridden by Human approval.

| Verification | Result | Audit tokens |
|---|---|---:|
| Independent review, Round 1 | FAIL | 1,918 |
| Independent review, Round 2 | PASS WITH LIMITATIONS | 1,698 |
| Total | Both findings resolved | 3,616 |

Implementation: [day71.py](day71.py)

## 6. What I Learned

I started this experiment expecting to find mistakes in AI-generated business decisions.

The defect I found was in the mechanism used to evaluate those decisions.

This experience reinforced the importance of independently reviewing the evaluation system before relying on its results to expand AI autonomy.

## 7. Limitations and Next Steps

The prototype aggregates manually recorded judgments.
It does not independently assess natural-language responses.

Six successful cases do not establish production reliability or justify expanded delegation.

The workload simulation remains hypothetical, and the independent review costs have not yet been calculated.

The next experiment will examine whether AI makes consistent decisions when presented with the same conditions multiple times.