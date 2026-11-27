
# Day 63: Permission Enforcement and Domain-Based Authority

## Objective

Translate Human-approved Delegation Boundaries into testable Python authorization rules.

Explore how Platform Agents should handle permission checks, changing instructions, and overlapping Human decision authorities.

**Goal: Reduce Tacit Knowledge While Increasing Agent Autonomy.**

Common rules: [Shared Framework](../AGENTS.md#shared-framework-end-to-end-partner-workflow-days-41-50) and [Delegation Model](../AGENTS.md#delegation-model-day-51).

This is Stage 23 of the End-to-End Partner Workflow.

Current Delegation Stage: `HUMAN_REVIEW`.

### Key Learning: From Tacit Knowledge to Explicit Authority

**Our goal is to reduce tacit knowledge while increasing Agent autonomy.**

By making decision ownership, approval requirements, and stop conditions explicit, Agents can operate independently within clear boundaries without relying on Human judgment for every routine action.

The design is not a simple organizational hierarchy. It is a domain-based decision model with mandatory clearance requirements.

**Core Principle: Domain-Based Authority + Mandatory Clearance.**

---

## Stage Specification

### Inputs
- Human-approved Delegation List
- Agency Agent's requested API action
- Platform Agent's permission assessment
- Required Domain Owner approvals and active holds
- Synthetic Python authorization test results
- Independent AI code reviews

### Stage-Specific Roles
- **Agency Agent:** Submits requests and clarifies rejected requests.
- **Platform Agent:** Evaluates requests against authorized rules and coordinates permitted actions.
- **Platform Partner Lead:** Coordinates Partner cases and cross-domain escalation.
- **Platform Engineering:** Owns API technical decisions and technical holds.
- **Platform Security:** Owns security-risk decisions and security holds.
- **Authorized Human Owners:** Approve actions and changes within their assigned domains.

### Stage-Specific Rules
- An action must be included in the approved Delegation Boundary.
- Platform Agent must verify authorization before simulated execution.
- Required Domain Owner approvals must be present.
- Any active Domain hold blocks execution.
- A new hold invalidates previous approvals in this prototype.
- Clearing a hold does not automatically restore authorization.
- Agency-specific approvals cannot be reused for another Agency.
- AI Agents cannot create, clear, or override Human approvals or holds.

### Outputs
- Authorization result: `DENIED`, `WAIT`, `HOLD`, or `AUTHORIZED`
- Simulated execution result: `SIMULATED`
- Reason and Next Owner
- Identified missing approvals or active holds
- Authorization results are separate from workflow Status (`WAIT`, `PROVISIONAL`, `CONTINUE`).

### Stop Conditions
- Action outside the approved Delegation Boundary
- Missing required approval
- Active technical or security hold
- Invalid or unrecognized Domain Owner

### Workflow
1. Agency Agent submits an action request.
2. Platform Agent evaluates the approved Delegation Boundary.
3. The authorization gate checks active holds and required approvals.
4. Unauthorized requests are denied, held, or routed for Human review.
5. Authorized requests may proceed within their approved scope.
6. New holds invalidate existing simulated approvals.
7. Execution can resume only after clearance and required re-approval.

---

## Applied to This Case

### Case

A fictional Commerce Platform supports Agency API integrations.

Agency A requests activation of an automatic token-renewal configuration.

The Platform Agent can evaluate the request, but changes must remain within the approved Delegation Boundary and relevant Human authorization.

All cases and approval records are synthetic.

### Q1 — Request Outside the Delegation Boundary

**Case:** Agency A requests automatic token-renewal activation, but the requested configuration change is outside the approved Delegation Boundary.

**Decision:** Reject automatic configuration changes when they are not included in the approved Delegation List. Successful technical tests do not grant execution authority.

**Execution:** Platform Agent checks the requested action against the approved list. If unauthorized, it stops and escalates to the Platform Partner Lead.

**Control:** The execution workflow must reject actions that are outside the approved permission scope.

**Outcome:** `DENIED` — unauthorized action.

**Learning:** Technical capability and execution authority are different.

### Q2 — Mandatory Permission Verification

**Case:** Platform Agent attempts to call a configuration API without first invoking a separate permission-check API.

**Decision:** Authorization must be verified before executing the requested action.

**Execution:** Platform Agent checks the requested operation against the Delegation List. Agency Agent may seek clarification about rejected requests and improve future submissions.

**Control:** Permission verification belongs in the mandatory execution path, not only in Agent instructions.

**Outcome:** `WAIT` — required Platform Engineering approval is missing in the final Python test.

**Learning:** Agent autonomy requires a reliable enforcement boundary.

### Q3 — Approved Action, New Technical Hold

**Case:** At 10:00, Human owners approve a test-environment configuration change. At 10:05, Platform Agent verifies permission. At 10:10, Platform Engineering issues a hold following a related API incident. Execution is scheduled for 10:15.

**Decision:** Suspend execution. A valid new technical hold overrides the earlier permission to proceed.

**Execution:** Platform Agent stops the operation, records the hold, and coordinates Agency communication through the Platform Partner Lead. Platform Engineering investigates and determines when its technical hold can be lifted.

**Control:** Define Domain-Based Authority and Mandatory Clearance. Before execution, check the latest holds and approvals across all required domains.

**Outcome:** `HOLD` until the relevant hold is cleared and required authorization is re-established.

**Learning:** A previously approved operation may become unauthorized when conditions change.

---

## Python and Independent AI Review Test Results

### First Python Implementation

The initial `day63.py` classified five synthetic scenarios successfully, including unauthorized actions, bypassed checks, Engineering holds, and missing approvals.

However, these passing tests did not establish that permission checks or Domain Owner identities were trustworthy.

### Independent AI Review

Command: `python3 week13/day63_review.py`

Two rounds of real Fugu API review were performed.

The first response was incomplete. The second review completed successfully after increasing the output limit and adding response-status checks.

Fugu identified the following issues:

| Finding | Improvement |
|---|---|
| Permission checks relied on caller-supplied information | Make authorization mandatory within the simulated execution path |
| Approvals and holds were not sufficiently controlled | Invalidate old approvals after holds; preserve Human-owned authorization |
| Approvals could be reused across Agencies | Scope approvals by Agency, action, and environment |
| Tests relied on `assert` side effects | Use explicit checks that also work with `python -O` |
| Overlapping Domain holds were not tested | Add multi-domain hold and clearance tests |

**Human evaluation:** Adopt these improvements within the synthetic prototype, without introducing a production authentication system.

Fugu remained advisory. It did not approve any external action.

### Final Python Test

Commands:

`python3 week13/day63.py`

`python3 -O week13/day63.py`

Both commands were executed locally.

| Test | Observed result |
|---|---|
| Outside Delegation Boundary | `DENIED` / PASS |
| Mandatory authorization gate | `WAIT` / PASS |
| Agency A scoped approval | `SIMULATED` / PASS |
| Cross-Agency approval reuse | `WAIT` / PASS |
| Engineering hold | `HOLD` / PASS |
| Approval attempted during hold | Rejected / PASS |
| Unknown Domain Owner | Rejected / PASS |
| Overlapping Security and Engineering holds | `HOLD` / PASS |
| After hold clearance | `WAIT` / PASS |
| After fresh approvals | `SIMULATED` / PASS |

**Result: 10/10 PASS in both execution modes.**

No external configuration API was called or modified.

`SIMULATED` means that authorization conditions were satisfied in the local prototype, not that a real configuration change was made.

---

## Governance

### Stage-Specific Audit Requirements

Record the requested Agency, action, environment, required approvals, active holds, authorization result, reason, and responsible Human owner.

Production audit integrity and authenticated identity are not implemented.

### Human Review Points
- **Platform Security:** Security-risk decisions and security hold clearance.
- **Platform Engineering:** Technical decisions and Engineering hold clearance.
- **Platform Partner Lead:** Partner coordination and cross-domain escalation.
- **Authorized Domain Owners:** Required approvals and decisions within their authority.

When responsibilities overlap, all required domain clearances must be satisfied. One domain cannot override another domain's active hold.

### Limitations and Future Compatibility
- All cases, approvals, holds, and execution results are synthetic.
- Domain Owner names are unauthenticated placeholders.
- Python state remains mutable and is not a protected authorization store.
- The mandatory gate applies to this simulated execution path; bypass prevention for real external APIs is unproven.
- Production identity verification, policy versioning, audit records, and real API enforcement remain future work.

Moving beyond simulation requires Platform Engineering and Security validation, with explicit authorization from the relevant Human owners.
