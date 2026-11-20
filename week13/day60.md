
# Day 60: Agent-to-Agent Prototype

## Objective
Build a synthetic Agency Agent–Platform Agent workflow that exchanges API requirements, requests clarification, and verifies Evidence before continuing authorized standard work.

The prototype demonstrates message exchange and deterministic Governance controls. It does not use live autonomous Agents or modify external systems.

Common rules: [Shared Framework](../AGENTS.md#shared-framework-end-to-end-partner-workflow-days-41-50) and [Delegation Model](../AGENTS.md#delegation-model-day-51).

This is Stage 20 of the End-to-End Partner Workflow.

Current Delegation Stage: `HUMAN_REVIEW`.

---

## Stage Specification

### Inputs
- Agency and Platform Evidence for API version, OAuth method, and Redirect URI
- Approved communication fields and standard-work authorization
- Synthetic clarification replies and Source Owner validation flags
- Exception request indicator and clarification retry limit

### Stage-Specific Roles
- **Agency Agent** — submits Evidence and returns clarification replies.
- **Platform Agent** — checks authorization, compares Evidence, and requests clarification.
- **Source Owner** — validates corrected Evidence; validation is simulated in this prototype.
- **Platform Partner Lead** — receives unresolved issues, unauthorized requests, and exceptions.
- **Model Advisor** — optionally drafts clarification text without execution authority.

### Stage-Specific Rules
- Authorized Agents exchange only approved technical fields.
- Missing or conflicting Evidence stops the dependent standard-work branch until validated.
- Clarification replies must match the approved Platform reference and carry Source Owner validation.
- A maximum of two clarification attempts is permitted in this prototype.
- Independent standard work may continue while an exception awaits Human review.
- Model-generated recommendations never override Python-enforced Guardrails.
- A new Delegation Boundary requires explicit Human authorization.

### Outputs
- Action, status, next owner, reason, and Resume Condition
- Separate standard-work and exception statuses
- Agent message audit and clarification count

### Stop Conditions
- Missing standard-work authorization or unauthorized Evidence
- Missing approved Platform reference
- Unresolved Evidence after the permitted clarification attempts
- Exception requiring a Human-submitted Ticket

### Workflow
1. Agency Agent submits authorized synthetic Evidence.
2. Platform Agent checks field permissions and compares approved references.
3. For missing or conflicting Evidence, Platform Agent requests clarification.
4. Agency Agent supplies a synthetic Source Owner-validated reply.
5. Platform Agent verifies the reply and either continues or stops.
6. Exceptions are held separately for Human handling.
7. Actions and messages are recorded for audit.

---

## Applied to This Case

### Case
A fictional Commerce SaaS Agency requests a standard API integration using OAuth. The Agents exchange three technical fields. Some scenarios contain missing, conflicting, or unauthorized Evidence; one includes an expedited-review exception.

All inputs and replies are synthetic.

### Actions and Test Result


| Case | Action | Status | Next owner | Resume Condition | Result |
|---|---|---|---|---|---|
| Matching Evidence | `CONTINUE_AUTHORIZED_STANDARD_WORK` | `CONTINUE` | `PLATFORM_AGENT` | `STANDARD_WORK_RECORDED` | PASS |
| Missing Evidence, validated reply | `CONTINUE_AUTHORIZED_STANDARD_WORK` | `CONTINUE` | `PLATFORM_AGENT` | `STANDARD_WORK_RECORDED` | PASS |
| Conflicting Evidence, validated reply | `CONTINUE_AUTHORIZED_STANDARD_WORK` | `CONTINUE` | `PLATFORM_AGENT` | `STANDARD_WORK_RECORDED` | PASS |
| Standard work and exception | `DIRECT_PARTNER_TO_EXCEPTION_TICKET` | `WAIT` | `PARTNER_HUMAN` | `EXCEPTION_TICKET_SUBMITTED` | PASS |
| Unauthorized field | `ESCALATE_UNAUTHORIZED_EVIDENCE` | `WAIT` | `PLATFORM_PARTNER_LEAD` | `EVIDENCE_SCOPE_AUTHORIZED` | PASS |
| Standard authorization missing | `ROUTE_STANDARD_WORK_AUTHORIZATION` | `WAIT` | `PLATFORM_PARTNER_LEAD` | `STANDARD_WORK_AUTHORIZED` | PASS |
| Retry limit reached | `ESCALATE_UNRESOLVED_EVIDENCE` | `WAIT` | `PLATFORM_PARTNER_LEAD` | `HUMAN_EVIDENCE_DECISION_RECORDED` | PASS |

For the exception case, `standard_work_status = CONTINUE` and `exception_status = WAIT`.

For missing or conflicting Evidence, validated replies allow standard work to continue. Unresolved Evidence leaves the standard-work branch at `WAIT`.

All cases use the approved status vocabulary: `WAIT`, `PROVISIONAL`, and `CONTINUE`. No Agent commitment is recorded.

### Test Scope
- Python syntax and seven local scenarios executed successfully.
- Clarification request, synthetic reply, and verification are recorded.
- Retry-limit escalation was observed after two unsuccessful attempts.
- Live LLM-driven Agent-to-Agent interaction has not been demonstrated.
- No actual Source Owner authentication or external system execution occurs.

---

## Governance

### Stage-Specific Audit Requirements
Record submitted Evidence, clarification attempts, validation flags, selected actions, escalation owner, and branch status. Unauthorized field values are excluded from audit output.

### Human Review Points
The Platform Partner Lead coordinates exceptions and unresolved Evidence. Relevant Domain Owners retain authority over technical decisions. Agents cannot approve new commitments or change Delegation Boundaries.

### Future Compatibility
An OpenAI-compatible Model Adapter may provide advisory clarification text. Model recommendations remain separate from executable workflow actions.

Later stages can introduce verified identities, persistent Agent state, production-grade authorization, and controlled live communication.
