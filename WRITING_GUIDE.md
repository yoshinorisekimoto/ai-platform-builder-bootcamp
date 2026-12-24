# Writing Guide — AI Platform Builder Bootcamp

## 1. Purpose

This guide establishes consistent writing and review standards across
the AI Platform Builder Bootcamp.

The project explores the intersection of Platform Partnerships
and AI Agent Management through practical business decisions,
experiments, and operational design.

The three central perspectives are:

- Growth — Business opportunities and partnership strategy.
- Efficiency — Resource allocation, workload, and cost-effectiveness.
- Risk — Reliability, decision authority, and governance.

The intended audience includes Platform Partnerships practitioners,
business leaders, and hiring managers.

## 2. Evolution of the Writing Format

| Period | Primary writing format |
|---|---|
| Days 01–40 | Learning records and foundational concepts |
| Days 41–43 | Detailed workflow specifications |
| Days 44–60 | Standardized workflow documentation |
| Days 61–70 | AI Agent Management and applied business judgment |
| Day 71 onward | Business case studies and experimental findings |

Historical articles retain their original formats.

The following writing standards apply from Day 71 onward.

## 3. Writing Principles

Each article should give readers a reason to keep reading.

- Start with a concrete business dilemma or an interesting finding.
- Make the central question clear within the opening paragraphs.
- Explain why the decision matters in practical terms.
- Preserve the author's professional judgment and reasoning.
- Include changes in thinking when they genuinely occurred.
- Document unexpected results, failures, and corrections honestly.
- Avoid inventing surprises, disagreements, or dramatic conclusions.
- Keep explanations accessible to readers without an engineering background.
- Avoid unnecessary repetition of established governance principles.

Each article should contribute a new decision, observation,
experiment, or practical insight.

## 4. Article Length and Language

- Write public articles entirely in English.
- Target 60–100 lines per article.
- Keep articles within 150 lines.
- Use short paragraphs and concise sentences.
- Use tables when they improve comprehension.
- Avoid unnecessary technical terminology and boilerplate.
- Use first-person language when expressing personal judgment.
- Keep established terminology consistent across articles.

Technical implementation details should primarily remain
in the accompanying Python file.

## 5. Article Structure

The following template is a reference.
Adapt section headings to the subject of each article.

```markdown
# Day [N] — [A compelling question or unexpected finding]

[Introduce the business dilemma, decision, or experimental finding.]

[Explain why it matters to the reader.]

## 1. Objective

[Explain the purpose of this exercise in one or two sentences.]

Common rules: [Shared Framework](../AGENTS.md#shared-framework-end-to-end-partner-workflow-days-41-50) and [Delegation Model](../AGENTS.md#delegation-model-day-51).

Current Delegation Stage: `[ACTUAL_DELEGATION_STAGE]`.

## 2. [Business Context or Decision]

[Describe the situation, constraints, available evidence,
and the author's decision.]

## 3. [Operational Approach]

[Explain execution, responsibilities, resource requirements,
and relevant trade-offs.]

## 4. [Experiment or Applied Case]

[Describe the test design, evaluation criteria,
and actual results when available.]

## 5. [Findings or Unexpected Results]

[Explain what happened, what failed, and what was corrected
when applicable.]

## 6. What I Learned

[Describe the practical insight and its implications
for future business decisions.]

## 7. Limitations and Next Steps

[Explain what remains unverified and what should be tested next.]

Implementation: [dayNN.py](dayNN.py)
```

Sections may be combined or omitted when they do not contribute
to the article.

Do not force every article into an identical structure.

### Mandatory Formatting Rules

- Discontinue sequential workflow Stage numbering from Day 71.
- Retain the Current Delegation Stage.
- Retain links to the Shared Framework and Delegation Model.
- Use the actual delegation status supported by the exercise.
- Include an implementation link when a Python file exists.
- Do not automatically restore historical template requirements.

## 6. Titles and Opening Paragraphs

Prefer titles that raise a meaningful question or communicate
an unexpected finding.

Examples:

- The AI Passed. The Evaluator Failed.
- Does a Second AI Justify Its Cost?
- Who Actually Saves Time When AI Takes Over?
- Can One AI Audit Its Own Work?
- Would You Trust an AI That Is Right 99% of the Time?

Avoid generic titles that describe only the learning topic.

Readers should understand the central dilemma before encountering
detailed specifications or implementation explanations.

## 7. Business Judgment and Decision-Making

Exercises should explore three dimensions:

- Decision — What should be done and why?
- Execution — How should it be implemented and measured?
- Control — What conditions determine success, failure,
  escalation, or termination?

These dimensions should inform the article without requiring
identical section headings.

Where relevant, distinguish between:

- Business value and implementation cost.
- Short-term workload and long-term efficiency.
- Total team workload and individual workload.
- Available capacity and required resources.
- Initial implementation and ongoing operations.
- Decision authority and execution responsibility.

Preserve the author's original reasoning when it is supported
by evidence.

Challenge unsupported assumptions and document meaningful
differences of opinion.

## 8. Roles and Responsibilities

Use established role names consistently.

| Role | Responsibility |
|---|---|
| Platform Partner Lead | Business priorities, coordination, and commitments |
| Platform Engineering | Technical feasibility, implementation, and maintenance |
| Legal | Legal interpretation and contractual decisions |
| Operations | Routine execution, monitoring, and operational verification |
| Domain Owner | Decisions within an assigned area of expertise |
| Platform AI | Authorized analysis and execution within approved boundaries |

Define any new role in one sentence.

The Platform Partner Lead coordinates cross-functional work.
Specialized teams retain responsibility for their respective domains.

Avoid assigning all technical, operational, and governance
responsibilities to a single individual.

## 9. Experimental Integrity

Apply the following principles whenever AI performance is evaluated.

- Define evaluation criteria before testing.
- Obtain Human approval of reference answers before testing.
- Keep reference answers hidden from the evaluated AI.
- Distinguish development cases from unseen evaluation cases.
- Separate observed results from hypothetical simulations.
- Distinguish Python verification from actual AI reasoning.
- Preserve initial failures, corrections, and subsequent results.
- Record Human decisions that change evaluation outcomes.
- Never report unexecuted tests as PASS.
- Never present estimated savings as demonstrated business results.

Where relevant, measure:

- Factual accuracy.
- Operating rule compliance.
- Overall pass rate.
- Critical misses and false positives.
- API costs and token consumption.
- Human workload.
- Processing time and service reliability.

Distinguish measured, estimated, and unavailable values.

Small experiments should be presented with appropriate limitations.
Successful test results alone do not authorize operational delegation.

## 10. Governance and Shared Rules

AGENTS.md remains the authoritative reference for shared
operating rules, vocabulary, and delegation boundaries.

Avoid reproducing shared rules in every article.

When workflow actions are documented, use:

- Action: `UPPERCASE_SNAKE_CASE`
- Status
- Next owner
- Resume condition, when applicable

Start action names with a base-form imperative verb.

Human approval requirements and established Domain Owner
authority remain applicable.

## 11. Confidentiality and Publication Policy

These rules apply to all published project content.

- Keep all scenarios industry-neutral.
- Use fictional organizations and synthetic business data.
- Avoid recruitment, employment, and hiring-related business scenarios.
- Never disclose employer-specific information.
- Never use identifiable customer or Partner information.
- Never disclose actual contracts, internal processes,
  proprietary information, or confidential business metrics.
- Consider indirect identification through combinations of details.
- Do not name specific AI models, vendors, or providers.
- Use neutral expressions such as "independent AI review"
  or "external model".

Professional experience may be described generally as
"over a decade of experience in Platform Partnerships."

Demonstrate expertise through the quality of business decisions,
operational design, and evaluation methods.

## 12. Independent Review and Publication

Before publication, review each article for:

- Business relevance and readability.
- Logical consistency.
- Accuracy of calculations and experimental results.
- Consistency with the accompanying implementation.
- Alignment with established roles and operating rules.
- Confidentiality and publication requirements.
- Clear disclosure of limitations.

Use independent AI review where appropriate.

Document material findings and corrections.
Do not imply independent verification when it has not occurred.

The author retains final responsibility for business judgment,
approval, and publication.

## 13. Optional Essays

When an exercise produces a particularly valuable insight,
consider a separate essay of 300–500 words.

An essay should explore a broader business or management question
through the author's experience and findings.

Essays are optional and should be published selectively.

## 14. Editorial Standard

A successful article should help readers understand:

- What decision needed to be made?
- Why was it difficult?
- What did the author decide?
- What evidence supported that decision?
- What happened during implementation or testing?
- What remains uncertain?
- What can readers apply to their own organizations?

The value of the project comes from the quality of its decisions,
experiments, and practical lessons.