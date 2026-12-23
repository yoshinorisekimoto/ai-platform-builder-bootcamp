# AI Platform Builder Bootcamp

I believe partner work is about to change: AI agents on the platform side and the partner side will soon work with each other directly. This self-directed bootcamp is how I am learning what that means in practice, and how I am searching for repeatable patterns that any partner team can standardize and scale. Everything here is built from daily case studies, not a production system.

The ongoing question is this: in partner-facing work, such as API integrations, partner prioritization, exception handling, and cross-functional execution, where can AI act safely, and where must a human still decide?

Each case study works through a realistic partnership scenario. AI structures the evidence and handles approved standard work; judgment, accountability, and trust-building stay with humans.

See the [Agent Operating Rules](AGENTS.md) for the current Human-AI responsibility boundaries.

## How to Read This Repository
Each daily entry works through a realistic Platform Partnerships scenario and makes the Human-AI boundary explicit: what the AI may do, what it must escalate, and what a human reviews. Earlier entries (Days 1–43) use a scenario-and-checklist format; from Day 44, each entry specifies one stage of the End-to-End Partner Workflow (inputs, rules, stop conditions) and then applies it to a test case. Entries build cumulatively — later cases reuse and refine rules established in earlier ones. From Day 51, a Platform Agent and a partner-side Agency Agent work together inside a Delegation Boundary pre-approved by the Platform Partner Lead. From Day 61, each case includes Decision / Execution / Control exercises alongside Python test results and independent AI review where applicable. From Day 65, entries use a compact, table-based format.

**Recommended reading order for reviewers (5–10 min):**

1. [Day 30](week07/day30.md) – Why a Human-AI boundary is needed
2. [Day 40](week09/day40.md) – The formalized Rules v1 (where Days 30–39 converge)
3. [Day 60](week13/day60.md) – Rules in action: a synthetic Agent-to-Agent prototype with Human gates
4. [Day 61](week13/day61.md) – Clarification Before Decision, context-aware delegation, and independent AI review

## AI Agent Management: From Tacit Knowledge to Explicit Delegation
A central challenge in AI Agent Management is translating Human tacit knowledge into explicit Delegation Boundaries.

Human managers consider context, uncertainty, urgency, risk, and business impact. AI Agents need clear objectives, authorized actions, and criteria for clarification and escalation.

**Core Principle: Clarification Before Decision**

When critical information is missing, Agents should ask targeted questions before making evidence-dependent decisions.

This does not mean stopping all work. Authorized activities may continue, but AI advice must not replace verified Evidence or Human authorization.

See [Day 61](week13/day61.md) for the applied case and independent AI review.

**Role-Based Autonomy**

Delegate a role and objective, not just tasks. The Agent investigates, analyzes, and recommends; the Platform Partner Lead acts as its manager, giving feedback and owning business decisions. Autonomy does not mean working in isolation.

See [Day 65](week14/day65.md) for the applied case.

**Earned Autonomy**

Reduce Human Review only after meeting measurable criteria, including Human-validated cases, zero critical misses, and explicit Human approval. A single critical miss restores full review.

See [Day 70](week15/day70.md) for the qualification design.

## Project Roadmap

See the [Bootcamp Roadmap](ROADMAP.md) for the Day 30–120 direction and milestones.
Milestones are directional and may evolve as the project develops.

## Featured Case Studies
These case studies explore practical partnership decisions, including partner exceptions, executive decision support, human-AI responsibility boundaries, Agent-to-Agent evidence reconciliation, and repeatable prioritization.

- [Day 23 - Strategic Partner Exception vs Platform Standardization](week05/day23.md)
- [Day 29 - AI-Assisted Executive Decision Brief with Human Guardrails](week06/day29.md)
- [Day 32 - Applying Agent Rules to a Standard API Request](week07/day32.md)
- [Day 56 - Agent-to-Agent Evidence Reconciliation](week12/day56.md)
- [Day 64 - Repeatable Prioritization and Alternative Planning](week13/day64.md)

## Topics
- AI Agent Workflows
- Platform Partnerships
- API Integration
- Partner Operations
- AI Governance
- Python
- GitHub

## Goals
- Build reusable platform frameworks.
- Design AI-assisted operational workflows.
- Explore API integration and cloud architecture.
- Create portfolio-ready projects.
- Continuously improve through practical experiments.

## Learning Journey

A week-by-week overview of the AI Platform Builder Bootcamp.

| Week | Focus | Details |
|---|---|---|
| 1 | AI development fundamentals and Git | [Days 1–4](LEARNING_JOURNEY.md#week-1) |
| 2 | AI task selection, troubleshooting, and team design | [Days 5–9](LEARNING_JOURNEY.md#week-2) |
| 3 | Role workflows, evidence controls, and approval gates | [Days 10–14](LEARNING_JOURNEY.md#week-3) |
| 4 | Incident workflows, evaluation, and development practice | [Days 15–19](LEARNING_JOURNEY.md#week-4) |
| 5 | Commercial pressure, platform risk, and exceptions | [Days 20–24](LEARNING_JOURNEY.md#week-5) |
| 6 | Commercial planning, stakeholder alignment, and executive decisions | [Days 25–29](LEARNING_JOURNEY.md#week-6) |
| 7 | Human-AI boundaries and evidence-based escalation | [Days 30–34](LEARNING_JOURNEY.md#week-7) |
| 8 | Data permission, standard work, and integrated governance | [Days 35–39](LEARNING_JOURNEY.md#week-8) |
| 9 | Rules v1, Partner intake, and evidence and permission controls | [Days 40–44](LEARNING_JOURNEY.md#week-9) |
| 10 | End-to-End Partner Workflow: Clarification, Decision, Communication, and Closure | [Days 45–49](LEARNING_JOURNEY.md#week-10) |
| 11 | Delegation, clarification limits, prioritization, and model governance | [Days 50–54](LEARNING_JOURNEY.md#week-11) |
| 12 | Agent-to-Agent clarification, evidence reconciliation, continuity, requirements, and exceptions | [Days 55–59](LEARNING_JOURNEY.md#week-12) |
| 13 | Agent-to-Agent prototype, independent AI review, permission enforcement, and repeatable prioritization | [Days 60–64](LEARNING_JOURNEY.md#week-13) |
| 14 | Role-based autonomy, decision revalidation, scoring calibration, and common governance | [Days 65–69](LEARNING_JOURNEY.md#week-14) |
| 15 | Earned autonomy and reliability evaluation | [Week 15](LEARNING_JOURNEY.md#week-15) |

[View the complete day-by-day journey](LEARNING_JOURNEY.md)

## Featured Projects

🚧 Under Development

### AI-assisted Partner Operations
Designing reusable AI-assisted workflows for partner operations, evidence validation, and human approval gates. Current daily case studies feed directly into this project.
➡️ [View Project](projects/ai-assisted-partner-operations/)