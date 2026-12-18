
# Day 68 — Scoring Calibration and Reproducibility

## 1. Objective and Key Learning

**Standardize scoring rules, control changes, and reduce management workload.**

Quantitative scoring alone does not guarantee consistent decisions.
Agents need common calculation methods, validated Evidence, and approved scoring criteria.

This is a beta prototype. Tacit knowledge will be progressively formalized through case-based testing and Human feedback.

Common rules: [Shared Framework](../AGENTS.md#shared-framework-end-to-end-partner-workflow-days-41-50) and [Delegation Model](../AGENTS.md#delegation-model-day-51).

This is Stage 28 of the End-to-End Partner Workflow.

Current Delegation Stage: `HUMAN_REVIEW`.

## 2. Stage Specification

| Component | Specification |
|---|---|
| Platform Agent | Proposes scoring criteria, evaluates projects and monitors benchmark changes |
| Platform Partner Lead | Approves criteria, thresholds, versions and final decisions |
| Scoring | Resource Efficiency (40), Timeline (20), Business Impact (20), Strategic Potential (20) |
| Evidence | Unsupported claims cannot produce formal scores |
| Version Control | Only approved, effective rules may be used for formal assessments |
| Preview | Unapproved or future-dated rules may be simulated without authorization |
| Outputs | Score, Evidence classification, rubric version and audit record |

Benchmark changes are evaluated against comparable six-month periods:

| Absolute change | Agent action |
|---|---|
| Below 5% | Record only |
| 5% to below 20% | Queue for quarterly reporting |
| 20% or above | Propose a review |

Duplicate proposals are suppressed using the rubric version, benchmark ID, period and observed values.
These thresholds are provisional, not empirically calibrated business standards.

## 3. Applied to This Case

### Q1 — Consistent Scoring

Different Agents may assign different scores to identical Evidence when their benchmarks differ.

Agents propose common scoring criteria; Humans approve them.
Identical inputs under the same rubric must produce identical scores.

### Q2 — Strategic Potential

| Criteria | Maximum points | Full-score target | Project F | Project G |
|---|---:|---:|---:|---:|
| Market reach | 4 | 30 Partners | 10 | 30 |
| Confirmed interest | 6 | 10 Partners | 8 | 3 |
| Reusability | 5 | 100% | 80% | 90% |
| Market growth | 5 | 20% | 5% | 20% |
| **Strategic score** | **20** | | **11.38** | **15.30** |

Scores are proportional to the targets, capped and rounded to two decimal places.

Market reach measures the potential Partner base. Confirmed interest adds a demand premium.
Increasing confirmed interest must never reduce the score when other inputs remain unchanged.

### Q3 — Controlled Rule Changes

A synthetic benchmark increases from $500 to $800 in expected monthly gross profit per Engineering hour (+60%).

| Project | Approved v1 | Proposed v2 |
|---|---:|---:|
| D | 76 | 64 |
| E | 74 | 65 |

Day 68 uses a newly calibrated rubric and illustrative supported inputs. The scores are not direct revisions of Day 67's scores.

The Agent proposes a review but continues using v1 until v2 is approved and effective.
Existing commitments are not automatically changed.

## 4. Implementation and Verification

Implementation: `week14/day68.py`
Reviewer: `week14/day68_review.py`

| Verification | Result |
|---|---|
| Initial independent AI review | PASS WITH LIMITATIONS |
| Second independent AI review | FAIL: scoring defect and Evidence visibility gap |
| Corrections | Duplicate scope, effective dates, preview isolation, scoring monotonicity and Evidence visibility |
| Final independent AI review | PASS WITH LIMITATIONS; F1–F5 resolved |
| Normal Python / Optimized Python (-O) | 40/40 PASS each |
| Audit records | 79 |

All 41 confirmed-interest counts from 0 to 40 were tested without a score decrease.

## 5. Governance and Beta Limitations

No resource allocation, rule activation or external operational action is authorized.

Timeline and Business Impact scores, Evidence classifications and period comparability are supplied as inputs.
Approval authentication, persistent audit and actual quarterly reporting are not implemented.

Approval dates must be added before formal historical use to prevent retroactive rubric activation.
Evidence upgrades may currently be suppressed as duplicate proposals, although they remain recorded in the audit.

Scoring targets and thresholds require further validation.
From Day 70 onward, test autonomous LLM reasoning on unseen synthetic cases to identify and progressively formalize remaining tacit knowledge.
