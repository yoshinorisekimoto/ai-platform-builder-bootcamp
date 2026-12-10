
# Day 64: Repeatable Prioritization and Alternative Planning

## Objective

Design a repeatable process for prioritizing Partner requests under limited Engineering capacity.

Enable Platform Agents to evaluate business priorities and generate feasible alternatives without making unauthorized commitments.

This is Stage 24 of the End-to-End Partner Workflow.

Current Delegation Stage: `HUMAN_REVIEW`.

Common rules: [Shared Framework](../AGENTS.md#shared-framework-end-to-end-partner-workflow-days-41-50) and [Delegation Model](../AGENTS.md#delegation-model-day-51).

### Key Learning: From Human Judgment to Repeatable Agent Planning

**Standardize the decision-making process, not the individual decision.**

Humans define business priorities, evaluation criteria, and authority boundaries. Agents apply those rules across Partner requests, collect missing information, and generate feasible plans.

**Core Principle: Human-Defined Rules + Agent-Generated Alternatives + Human Authorization.**

The goal is not to make every Partner decision identical, but to make the evaluation process transparent, consistent, and reusable.

---

## Stage Specification

### Inputs
- Partner requirements and business objectives
- Engineering capacity and estimated effort
- Confirmed critical incidents
- Business and technical Evidence
- Human-defined scoring criteria and weights
- Delegation Boundaries and Rulebook version

### Stage-Specific Roles
- **Agency Agent:** Provides Partner requirements and clarifies business or scheduling constraints.
- **Platform Agent:** Collects Evidence, applies scoring rules, and prepares alternatives.
- **Platform Engineering:** Confirms incident severity, estimates effort, and validates technical feasibility.
- **Platform Partner Lead:** Owns prioritization, Partner coordination, and business commitments.
- **Authorized Human Owners:** Approve relevant rules, resource allocation, and execution.

### Stage-Specific Rules
- Confirmed critical incidents take priority over normal business scoring.
- Criticality must be supported by Engineering confirmation and Evidence.
- Noncritical work is evaluated using a common scoring framework.
- Strategic importance is a scoring factor, not an automatic priority.
- Missing or invalid Evidence prevents normal scoring.
- Alternative plans must fit available Engineering capacity.
- Agents may propose plans but cannot approve resource allocation or launch commitments.
- Rulebook changes require Human authorization.
- Each plan must identify the Rulebook version and scoring weights.

### Outputs
- Criticality assessment and Evidence status
- Scores for eligible optional work
- Feasible alternative plans and required Engineering hours
- Missing Evidence and escalation information
- Rulebook version and scoring weights
- Recommendations for Human review

Planning results are separate from workflow Status (`WAIT`, `PROVISIONAL`, `CONTINUE`).

### Stop Conditions
- Criticality or required Evidence is unverified
- Confirmed critical work exceeds Engineering capacity
- Necessary technical constraints remain unresolved
- Requested execution exceeds the Delegation Boundary
- Resource allocation or commitments require Human authorization

### Workflow
1. Agency Agents submit requirements and constraints.
2. Platform Agent collects Evidence.
3. Platform　Engineering confirms severity and estimates effort.
4. Critical work is identified before ordinary scoring.
5. Eligible requests are scored using the Rulebook.
6. Platform Agent generates capacity-feasible alternatives.
7. Human reviews and approves the final allocation.
8. Approved Rulebook improvements become reusable rules.

---

## Applied to This Case

### Case

A fictional Commerce Platform has 20 Engineering hours available this week.

| Agency | Request | Hours | Business Context |
|---|---|---:|---|
| A | New integration launch | 12 | Potential $100K monthly revenue |
| B | Existing integration expansion | 8 | Potential $40K monthly revenue increase |
| C | API incident resolution | 10 | Potential impact on $80K monthly revenue |

Total required effort is 30 hours.

All business figures and scenarios are synthetic.

### Q1 — Prioritization Under Capacity Constraints

**Case:** Three Agencies compete for limited Engineering resources. Agency C reports an incident whose severity is initially unknown.

**Decision:** Investigate C first. Confirmed critical incidents should receive priority because Platform reliability cannot be evaluated solely through revenue.

**Execution:** Platform Agent collects Evidence and generates feasible alternatives. Agency Agents clarify requirements and business impact.

**Control:** Separate Criticality checks from Business Scoring and Capacity Planning.

**Outcome:** C receives mandatory priority only after Engineering confirms its severity. Final resource allocation remains Human-controlled.

**Learning:** Critical incidents and routine business priorities require different evaluation mechanisms.

### Q2 — Negotiating Feasible Alternatives

**Case:** Engineering confirms C is critical and requires 10 hours. Agency A can run a limited Pilot in 6 hours instead of completing a 12-hour launch. Agency B requires 8 hours and may otherwise wait four weeks.

**Decision:** Prioritize C. Compare A and B based on business value, development effort, and future opportunities. Clarify what A's Pilot achieves and how it leads to a full launch.

**Execution:** Platform Agent gathers information and works with Agency Agents to prepare feasible alternatives.

**Control:** Standardize Criticality, Business Scoring, Capacity, and Delegation checks. Human approves resource allocation and launch commitments.

**Outcome:** Workflow Status `WAIT` — Human allocation decision required.

**Learning:** Agents can generate alternatives without independently making business commitments.

### Q3 — Turning Human Judgment into Explicit Rules

**Case:** In the exercise's initial business-weighted evaluation, the Agent favors C plus B. The Platform Partner Lead prefers C plus A's Pilot because A could enable entry into a strategically important new market.

**Decision:** The Lead's choice (C plus A's Pilot) is reasonable if its strategic value and Pilot benefits are supported by Evidence.

**Execution:** Agents do not independently rewrite their rules. Humans make strategic reasoning explicit and update the Rulebook. Agents apply the revised criteria consistently.

**Control:** Use transparent scoring criteria covering business impact, strategic importance, Partner impact, and Engineering efficiency.

**Outcome:** Workflow Status `WAIT` — Human decision and any proposed Rulebook change require approval.

**Learning:** Human judgment should improve reusable rules, not become unexplained Agent preferences.

---

## Repeatable Prioritization Rulebook

### Proposed Scoring Criteria

| Criteria | Maximum Points | Evaluation |
|---|---:|---|
| Business Impact | 35 | Revenue and business contribution |
| Strategic Importance | 30 | Market entry and Ecosystem expansion |
| Partner Impact | 20 | Customer and Partner relationship impact |
| Engineering Efficiency | 15 | Benefit relative to required resources |
| **Total** | **100** | |

Each category uses:
- `HIGH`: 100% of allocated points
- `MEDIUM`: 50% of allocated points
- `LOW`: 0% of allocated points

These weights and levels are illustrative, not validated commercial metrics.

A Strategic Partner does not automatically outrank an existing Partner. Higher business value or Partner impact can reverse the ranking.

Critical incidents remain outside ordinary scoring.

---

## Python Implementation and Results

File: `week13/day64.py`

### Planning Results under the Proposed Rulebook

| Alternative | Hours | Optional-Work Points |
|---|---:|---:|
| C critical fix + A limited Pilot | 16 | 72.5 |
| C critical fix + B expansion | 18 | 62.5 |
| C critical fix only | 10 | 0 |

Under the original business-weighted criteria, C + B ranked first in the Q3 exercise. The table shows the proposed Rulebook's illustrative Python results, not that earlier evaluation.

Points exclude mandatory critical work and do not represent verified financial value.

A separate reweighting test increased Business Impact from 35 to 50 points and reduced Strategic Importance from 30 to 15. Under those example weights, B ranked ahead of A.

Changing weights recalculates recommendations; it does not authorize a new Rulebook.

### Independent AI Review

File: `week13/day64_review.py`

A real independent AI review identified defects in Evidence handling, input validation, and Rulebook provenance. After corrections, a subsequent review completed with:

**Assessment: PASS WITH LIMITATIONS.**

The completed review identified three additional issues:

| Finding | Final Correction |
|---|---|
| String `"false"` could pass Evidence validation | Require Boolean `True` and test rejection |
| Plan score could imply whole-plan value | Label it as an optional-work subtotal |
| Printed plans omitted Case IDs | Display Agency and Case ID together |

Human selected these limited corrections. The Rulebook design remained unchanged.

### Final Local Test

Commands:

`python3 week13/day64.py`

`python3 -O week13/day64.py`

Both were executed locally and ended with:

`All Day 64 tests passed. Human retains final allocation and commitments.`

Verified cases included criticality, capacity constraints, Rulebook changes, missing Evidence, invalid inputs, shortfall escalation, and strict Boolean checks.

The final corrections were tested locally after the completed independent　review; no additional independent review was performed.

No external API operation, resource allocation, or Partner commitment occurred.

---

## Governance

### Stage-Specific Audit Requirements

Record Agency, Case ID, Evidence reference, criticality confirmation, ratings, Rulebook version, weights, Engineering capacity, alternative plans, and Human decision.

### Human Review Points
- **Platform Engineering:** Incident severity, estimates, and technical feasibility.
- **Platform Partner Lead:** Strategic priorities, resource allocation, and Partner commitments.
- **Authorized Human Owners:** Rulebook changes, Delegation Boundaries, and execution authorization.

### Limitations and Future Compatibility
- All cases, ratings, and Evidence references are synthetic; identity and Evidence are not authenticated.
- Scoring weights are illustrative and require business validation.
- Dependencies, deadlines, specialized skills, and other operational constraints are not fully modeled.
- Production Rulebook approval enforcement and access controls are not implemented.

Future work should improve Evidence provenance and constraint modeling before expanding Agent autonomy.

**Day 64 Outcome: A repeatable, Human-governed process for evaluating Partner priorities and generating feasible Engineering plans.**
