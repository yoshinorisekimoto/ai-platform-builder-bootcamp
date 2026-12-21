"""Day 69 — Common Governance Integration.

Synthetic, deterministic prototype. No credentials, external APIs, external
communications, approval execution, or operational actions are used.
Run from the repository root with python3 week14/day69.py (or python3 -O).
"""

from dataclasses import dataclass
from hashlib import sha256
from math import isfinite
from pathlib import Path
import re
from typing import Optional


NOT_SENT = "NOT_SENT"
NO_DECISION = "NO_HUMAN_DECISION"
PENDING_DECISION = "PENDING_HUMAN_DECISION"
COMMUNICATION_STATUSES = {
    NOT_SENT, "SENT_WITH_HUMAN_AUTHORIZATION", "UNKNOWN",
}
_ACTION_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*$")
_CRITERION_RE = re.compile(r"^(>=|<=|==|>|<)(-?\d+(?:\.\d+)?)$")
_ACTION_VERBS = {
    "ACCEPT", "APPROVE", "ASSESS", "BLOCK", "CONFIRM", "DEFINE",
    "ESCALATE", "EVALUATE", "HOLD", "RECORD", "REJECT", "REQUEST",
    "RESOLVE", "REVIEW", "REUSE", "RUN", "RETEST", "UPDATE", "VERIFY",
}


@dataclass(frozen=True)
class Escalation:
    issue: str
    next_owner: str
    domain_owner: str
    required_action: str
    resume_condition: str


@dataclass(frozen=True)
class AuditRecord:
    """The six required audit fields, plus structured escalation detail."""

    evidence_used: tuple
    missing_or_conflicting_information: tuple
    workflow_action: str
    escalation_recipient: str
    human_approval_or_decision: str
    external_communication_status: str
    escalation: Optional[Escalation] = None


class HumanDecision:
    APPROVED = "APPROVED"
    PENDING = "PENDING"
    REJECTED = "REJECTED"


class EvidenceStatus:
    VERIFIED = "VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    CONFLICTING = "CONFLICTING"


@dataclass(frozen=True)
class ApprovalEvidence:
    evidence_id: str
    partner_id: str
    scope: tuple
    source: str
    source_owner: str
    validation_status: str
    observations: tuple


@dataclass(frozen=True)
class Approval:
    approval_id: str
    subject_id: str
    scope: tuple
    criteria: Optional[tuple]
    permitted_actions: tuple
    decision: str
    decided_by: Optional[str]


@dataclass(frozen=True)
class ApprovalRequest:
    subject_id: str
    display_name: str
    scope: tuple
    criteria: Optional[tuple]
    action: str
    domain_owner: str
    evidence: tuple


@dataclass(frozen=True)
class ApprovalResult:
    outcome: str
    reused_approval_id: Optional[str] = None
    escalation: Optional[Escalation] = None
    authorization_status: str = "NOT_REUSED"
    result_status: str = "NOT_EVALUATED"
    human_review_required: bool = True


@dataclass(frozen=True)
class TestEvidence:
    source_sha256: str
    test_names: tuple
    all_passed: bool


@dataclass(frozen=True)
class ReviewResult:
    api_response_completed: bool
    verdict: str
    review_accepted: bool
    source_sha256: str
    final_authorized_by_human: bool = False


@dataclass(frozen=True)
class AgentCounts:
    critical_cases: int
    clean_cases: int
    detected_violations: int
    missed_violations: int
    false_positives: int


@dataclass(frozen=True)
class AgentMetrics:
    detection_rate_percent: float
    missed_violation_rate_percent: float
    false_positives: int
    false_positive_rate_percent: float
    overall_accuracy_percent: float
    reporting_volume: int
    reporting_volume_percent: float
    human_review_required: bool = True


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _valid_pairs(value, *, allow_none=False):
    """Validate explicit, unique-key (name, value) tuples."""
    if value is None:
        return allow_none
    if type(value) is not tuple or not value:
        return False
    keys = []
    for pair in value:
        if (type(pair) is not tuple or len(pair) != 2
                or not _nonempty(pair[0]) or not _nonempty(pair[1])):
            return False
        keys.append(pair[0])
    return len(keys) == len(set(keys))


def _valid_criteria(value, *, allow_none=False):
    return (
        _valid_pairs(value, allow_none=allow_none)
        and (value is None or all(
            _CRITERION_RE.fullmatch(expression) is not None
            for _, expression in value
        ))
    )


def _canonical(pairs):
    return tuple(sorted(pairs))


def _valid_action(value):
    return (
        isinstance(value, str)
        and _ACTION_RE.fullmatch(value) is not None
        and value.split("_", 1)[0] in _ACTION_VERBS
    )


def _valid_audit_record(record):
    if not isinstance(record, AuditRecord):
        return False
    decision = record.human_approval_or_decision
    decision_parts = decision.split(":") if isinstance(decision, str) else ()
    decision_valid = (
        decision in (NO_DECISION, PENDING_DECISION)
        or (len(decision_parts) == 3
            and decision_parts[0] in (
                "EXISTING_HUMAN_APPROVAL", "HUMAN_APPROVED",
                "HUMAN_REJECTED",
            )
            and all(_nonempty(part) for part in decision_parts[1:]))
    )
    communication_valid = (
        isinstance(record.external_communication_status, str)
        and record.external_communication_status in COMMUNICATION_STATUSES
        and (record.external_communication_status
             != "SENT_WITH_HUMAN_AUTHORIZATION"
             or (len(decision_parts) == 3 and decision_parts[0] in (
                 "EXISTING_HUMAN_APPROVAL", "HUMAN_APPROVED"
             )))
    )
    return (
        type(record.evidence_used) is tuple
        and all(_nonempty(item) for item in record.evidence_used)
        and type(record.missing_or_conflicting_information) is tuple
        and all(_nonempty(item)
                for item in record.missing_or_conflicting_information)
        and _valid_action(record.workflow_action)
        and _nonempty(record.escalation_recipient)
        and (record.escalation is None
             or record.escalation_recipient == "PLATFORM_PARTNER_LEAD")
        and decision_valid
        and communication_valid
        and (record.escalation is None
             or (isinstance(record.escalation, Escalation)
                 and (not _escalation_errors(record.escalation)
                      or record.workflow_action
                      == "REJECT_INCOMPLETE_ESCALATION")))
        and (not record.workflow_action.startswith("ESCALATE_")
             or (record.escalation is not None
                 and record.escalation.next_owner == "PLATFORM_PARTNER_LEAD"
                 and record.escalation_recipient == "PLATFORM_PARTNER_LEAD"
                 and not _escalation_errors(record.escalation)))
        and (record.escalation is None
             or not _nonempty(record.escalation.issue)
             or "conflict" not in record.escalation.issue.lower()
             or bool(record.missing_or_conflicting_information))
    )


def record_audit(audit, evidence_used, missing_or_conflicting_information,
                 workflow_action, escalation_recipient,
                 human_approval_or_decision,
                 external_communication_status, escalation=None):
    """Append a complete, schema-checked audit record."""
    record = AuditRecord(
        evidence_used, missing_or_conflicting_information, workflow_action,
        escalation_recipient, human_approval_or_decision,
        external_communication_status, escalation,
    )
    if not _valid_audit_record(record):
        raise ValueError("Incomplete standardized audit record")
    audit.append(record)
    return record


def _clean_audit_items(items):
    if type(items) is not tuple:
        return (), False
    valid = tuple(item for item in items if _nonempty(item))
    return valid, len(valid) == len(items)


def _record(audit, evidence=(), missing=(), action="RECORD_GOVERNANCE_EVENT",
            recipient="NONE", decision=NO_DECISION, escalation=None):
    evidence_items, evidence_valid = _clean_audit_items(evidence)
    missing_items, missing_valid = _clean_audit_items(missing)
    if not evidence_valid:
        missing_items += ("Evidence audit input was incomplete or malformed",)
    if not missing_valid:
        missing_items += ("Audit detail input was incomplete or malformed",)
    return record_audit(
        audit, evidence_items, missing_items, action, recipient, decision,
        NOT_SENT, escalation,
    )


def audit_is_complete(audit):
    return type(audit) is list and all(_valid_audit_record(row) for row in audit)


def _escalation_errors(escalation):
    if not isinstance(escalation, Escalation):
        return ["Escalation must be an Escalation record"]
    errors = []
    for field_name in ("issue", "next_owner", "domain_owner",
                       "required_action", "resume_condition"):
        if not _nonempty(getattr(escalation, field_name)):
            errors.append("Escalation field is required: " + field_name)
    if (_nonempty(escalation.next_owner)
            and escalation.next_owner != "PLATFORM_PARTNER_LEAD"):
        errors.append("Escalations must route through PLATFORM_PARTNER_LEAD")
    if (_nonempty(escalation.required_action)
            and not _valid_action(escalation.required_action)):
        errors.append("required_action must be imperative UPPER_SNAKE_CASE")
    return errors


def validate_escalation(escalation, audit, evidence=(), missing=()):
    """Audit a valid escalation or reject and record an incomplete one."""
    errors = _escalation_errors(escalation)
    evidence_items, evidence_valid = _clean_audit_items(evidence)
    missing_items, missing_valid = _clean_audit_items(missing)
    if not evidence_valid:
        errors.append("Escalation Evidence must be a complete tuple")
    if not missing_valid:
        errors.append("Missing/conflicting details must be a complete tuple")
    if (isinstance(escalation, Escalation)
            and _nonempty(escalation.issue)
            and "conflict" in escalation.issue.lower()
            and not missing_items):
        errors.append("Conflicting escalation must identify the conflict")
    if errors:
        _record(
            audit, evidence=evidence_items,
            missing=missing_items + tuple(errors),
            action="REJECT_INCOMPLETE_ESCALATION",
            recipient="PLATFORM_PARTNER_LEAD", decision=PENDING_DECISION,
            escalation=escalation if isinstance(escalation, Escalation) else None,
        )
        raise ValueError("Incomplete escalation: " + "; ".join(errors))

    _record(
        audit, evidence=evidence_items, missing=missing_items,
        action="ESCALATE_TO_OWNER",
        recipient=escalation.next_owner, decision=PENDING_DECISION,
        escalation=escalation,
    )
    return escalation


def _approval_errors(approval):
    if not isinstance(approval, Approval):
        return ["Approval registry contains an invalid record"]
    errors = []
    for field_name in ("approval_id", "subject_id"):
        if not _nonempty(getattr(approval, field_name)):
            errors.append("Approval field is required: " + field_name)
    if not _valid_pairs(approval.scope):
        errors.append("Approval scope must be explicit")
    if not _valid_criteria(approval.criteria, allow_none=True):
        errors.append("Approval criteria must use explicit numeric comparisons")
    if (type(approval.permitted_actions) is not tuple
            or not approval.permitted_actions
            or any(not _valid_action(action)
                   for action in approval.permitted_actions)):
        errors.append("Approval must list explicit permitted actions")
    if approval.decision not in (
            HumanDecision.APPROVED, HumanDecision.PENDING,
            HumanDecision.REJECTED):
        errors.append("Unknown Human decision state")
    if approval.decision in (HumanDecision.APPROVED, HumanDecision.REJECTED):
        if not _nonempty(approval.decided_by):
            errors.append("Completed Human decision requires a decision-maker")
    elif approval.decided_by is not None:
        errors.append("Pending decision must not name an approver")
    return errors


def _request_errors(request):
    if not isinstance(request, ApprovalRequest):
        return ["Approval request must be an ApprovalRequest record"]
    errors = []
    for field_name in ("subject_id", "display_name", "action", "domain_owner"):
        if not _nonempty(getattr(request, field_name)):
            errors.append("Request field is required: " + field_name)
    if not _valid_pairs(request.scope):
        errors.append("Requested scope must be explicit")
    if not _valid_criteria(request.criteria, allow_none=True):
        errors.append("Requested criteria must use explicit numeric comparisons")
    if (_nonempty(request.action) and not _valid_action(request.action)):
        errors.append("Requested action must be imperative UPPER_SNAKE_CASE")
    errors.extend(_evidence_errors(request.evidence))
    return errors


def _evidence_errors(evidence):
    if type(evidence) is not tuple or not evidence:
        return ["Approval decision requires recorded Evidence"]
    errors = []
    ids = []
    for item in evidence:
        if not isinstance(item, ApprovalEvidence):
            errors.append("Evidence must use the governed ApprovalEvidence type")
            continue
        for field_name in ("evidence_id", "partner_id", "source", "source_owner"):
            if not _nonempty(getattr(item, field_name)):
                errors.append("Evidence field is required: " + field_name)
        if not _valid_pairs(item.scope):
            errors.append("Evidence test scope must be explicit")
        if item.validation_status not in (
                EvidenceStatus.VERIFIED, EvidenceStatus.UNVERIFIED,
                EvidenceStatus.CONFLICTING):
            errors.append("Unknown Evidence validation status")
        if not _valid_pairs(item.observations):
            errors.append("Evidence observations must be explicit")
        if _nonempty(item.evidence_id):
            ids.append(item.evidence_id)
    if len(ids) != len(set(ids)):
        errors.append("Evidence IDs must be unique")
    return errors


def _evidence_refs(evidence):
    if type(evidence) is not tuple:
        return ()
    return tuple(
        item.evidence_id for item in evidence
        if isinstance(item, ApprovalEvidence) and _nonempty(item.evidence_id)
    )


def _evidence_scope_mismatches(request, approvals):
    """Require Evidence to identify the requested Partner and exact test scope."""
    partner_approvals = tuple(
        approval for approval in approvals
        if approval.subject_id == request.subject_id
    )
    approved_scopes = tuple(
        approval.scope for approval in partner_approvals
        if _canonical(approval.scope) == _canonical(request.scope)
    )
    expected_scopes = approved_scopes or (request.scope,)
    mismatches = []
    for item in request.evidence:
        if item.partner_id != request.subject_id:
            mismatches.append(
                "Evidence {} belongs to Partner {}, not {}".format(
                    item.evidence_id, item.partner_id, request.subject_id
                )
            )
        if not any(_canonical(item.scope) == _canonical(scope)
                   for scope in expected_scopes):
            mismatches.append(
                "Evidence {} test scope {} does not match approved/requested "
                "scope {}".format(
                    item.evidence_id, item.scope,
                    " or ".join(str(scope) for scope in expected_scopes),
                )
            )
        for approval in partner_approvals:
            if (_canonical(approval.scope) == _canonical(request.scope)
                    and (item.partner_id != approval.subject_id
                         or _canonical(item.scope)
                         != _canonical(approval.scope))):
                mismatches.append(
                    "Evidence {} does not match approval {} Partner/test scope"
                    .format(item.evidence_id, approval.approval_id)
                )
    return tuple(mismatches)


def _evidence_conflicts(evidence):
    conflicts = [
        "Evidence {} is marked conflicting".format(item.evidence_id)
        for item in evidence
        if item.validation_status == EvidenceStatus.CONFLICTING
    ]
    observed = {}
    for item in evidence:
        for key, value in item.observations:
            try:
                number = float(value)
                normalized = ("number", number) if isfinite(number) else (
                    "text", value
                )
            except ValueError:
                normalized = ("text", value)
            observed.setdefault(key, []).append((normalized, item.evidence_id,
                                                 value))
    for key, values in observed.items():
        if len({value[0] for value in values}) > 1:
            detail = ", ".join(
                "{}={}".format(evidence_id, value)
                for _, evidence_id, value in values
            )
            conflicts.append("Conflicting Evidence for {}: {}".format(
                key, detail
            ))
    return tuple(conflicts)


def _evidence_conflict(evidence):
    return bool(_evidence_conflicts(evidence))


def _evidence_quality(evidence):
    conflicts = _evidence_conflicts(evidence)
    if conflicts:
        return "CONFLICTING", conflicts
    unverified = tuple(
        "Evidence {} is not source-owner verified".format(item.evidence_id)
        for item in evidence
        if item.validation_status != EvidenceStatus.VERIFIED
    )
    if unverified:
        return "UNVERIFIED", unverified
    return "VERIFIED", ()


def _evaluate_criteria(criteria, evidence):
    """Return result status and a reason; do not infer absent measurements."""
    for key, expression in criteria:
        match = _CRITERION_RE.fullmatch(expression)
        operator, target_text = match.groups()
        values = [value for item in evidence
                  for observed_key, value in item.observations
                  if observed_key == key]
        if not values:
            return "MISSING_CRITERION_EVIDENCE", (
                "Required Evidence is missing: " + key,
            )
        try:
            numbers = {float(value) for value in values}
            target = float(target_text)
        except ValueError:
            return "INVALID_CRITERION_EVIDENCE", (
                "Criterion Evidence is not numeric: " + key,
            )
        if not isfinite(target) or any(not isfinite(value) for value in numbers):
            return "INVALID_CRITERION_EVIDENCE", (
                "Criterion Evidence must be finite: " + key,
            )
        if len(numbers) != 1:
            return "CONFLICTING_EVIDENCE", (
                "Conflicting Evidence values for " + key,
            )
        actual = next(iter(numbers))
        passed = {
            ">=": actual >= target,
            "<=": actual <= target,
            ">": actual > target,
            "<": actual < target,
            "==": actual == target,
        }[operator]
        if not passed:
            return "BELOW_CRITERION", (
                "Observed {}={} does not satisfy {}{}".format(
                    key, actual, operator, target_text
                ),
            )
    return "ACCEPTED", ()


def _approval_escalation(issue, action, resume, domain_owner, evidence, audit,
                         missing=()):
    escalation = Escalation(
        issue=issue,
        next_owner="PLATFORM_PARTNER_LEAD",
        domain_owner=domain_owner,
        required_action=action,
        resume_condition=resume,
    )
    validate_escalation(
        escalation, audit, evidence=_evidence_refs(evidence), missing=missing
    )
    return escalation


def evaluate_approval_reuse(request, approvals, audit):
    """Reuse only a Human approval whose explicit scope, criteria and action match.

    This classifies authorization; it does not execute the approved action.
    """
    errors = _request_errors(request)
    if type(approvals) is not tuple:
        errors.append("Approvals must be supplied as an immutable tuple")
    else:
        for approval in approvals:
            errors.extend(_approval_errors(approval))
        approval_ids = [
            approval.approval_id for approval in approvals
            if isinstance(approval, Approval)
            and _nonempty(approval.approval_id)
        ]
        if len(approval_ids) != len(set(approval_ids)):
            errors.append("Approval IDs must be unique")

    if errors:
        evidence = (_evidence_refs(request.evidence)
                    if isinstance(request, ApprovalRequest) else ())
        evidence_errors = tuple(_evidence_errors(request.evidence)) \
            if isinstance(request, ApprovalRequest) else ()
        if (isinstance(request, ApprovalRequest)
                and tuple(errors) == evidence_errors
                and _nonempty(request.domain_owner)):
            escalation = _approval_escalation(
                "Required Evidence is missing or incomplete",
                "REQUEST_MISSING_EVIDENCE", "GOVERNED_EVIDENCE_RECORDED",
                request.domain_owner, request.evidence, audit,
                missing=tuple(errors),
            )
            return ApprovalResult(
                "EVIDENCE_REQUIRES_REVIEW", escalation=escalation,
                authorization_status="NOT_REUSED",
                result_status="EVIDENCE_MISSING_OR_MALFORMED",
            )
        _record(
            audit, evidence=evidence, missing=tuple(errors),
            action="REJECT_INVALID_APPROVAL_INPUT", recipient="NONE",
            decision=NO_DECISION,
        )
        raise ValueError("Invalid approval input: " + "; ".join(errors))

    evidence_refs = _evidence_refs(request.evidence)
    scope_issues = _evidence_scope_mismatches(request, approvals)
    if scope_issues:
        escalation = _approval_escalation(
            "Evidence Partner or test scope does not match the approval",
            "VERIFY_EVIDENCE_SCOPE", "EVIDENCE_PARTNER_AND_SCOPE_VERIFIED",
            request.domain_owner, request.evidence, audit,
            missing=scope_issues,
        )
        return ApprovalResult(
            "EVIDENCE_SCOPE_REQUIRES_REVIEW", escalation=escalation,
            authorization_status="NOT_REUSED",
            result_status="EVIDENCE_SCOPE_MISMATCH",
        )

    evidence_quality, evidence_issues = _evidence_quality(request.evidence)
    if evidence_quality != "VERIFIED":
        conflict = evidence_quality == "CONFLICTING"
        escalation = _approval_escalation(
            "Conflicting Evidence requires resolution" if conflict
            else "Evidence validation is incomplete",
            "RESOLVE_EVIDENCE_CONFLICT" if conflict else "VERIFY_EVIDENCE",
            "EVIDENCE_CONFLICT_RESOLVED" if conflict else "EVIDENCE_VERIFIED",
            request.domain_owner, request.evidence, audit,
            missing=evidence_issues,
        )
        return ApprovalResult(
            "EVIDENCE_REQUIRES_REVIEW", escalation=escalation,
            authorization_status="NOT_REUSED",
            result_status=evidence_quality,
        )

    if request.criteria is None:
        escalation = _approval_escalation(
            "Approval criteria are undefined", "REQUEST_APPROVAL_CRITERIA",
            "APPROVAL_CRITERIA_RECORDED", request.domain_owner,
            request.evidence, audit,
        )
        return ApprovalResult("ESCALATE_UNDEFINED_CRITERIA", escalation=escalation)

    subject_approvals = tuple(
        approval for approval in approvals
        if approval.subject_id == request.subject_id
    )
    same_scope = tuple(
        approval for approval in subject_approvals
        if _canonical(approval.scope) == _canonical(request.scope)
    )
    same_basis = tuple(
        approval for approval in same_scope
        if approval.criteria is not None
        and _canonical(approval.criteria) == _canonical(request.criteria)
    )
    decisions = {approval.decision for approval in same_basis}
    if len(decisions) > 1:
        conflict_details = tuple(
            "Approval {} has Human decision {}".format(
                item.approval_id, item.decision
            )
            for item in same_basis
        )
        escalation = _approval_escalation(
            "Matching approval records contain conflicting Human decisions",
            "RESOLVE_APPROVAL_CONFLICT", "APPROVAL_CONFLICT_RESOLVED",
            request.domain_owner, request.evidence, audit,
            missing=conflict_details,
        )
        return ApprovalResult(
            "ESCALATE_CONFLICTING_APPROVALS", escalation=escalation,
            authorization_status="ESCALATION_REQUIRED",
        )

    reusable = tuple(
        approval for approval in same_basis
        if approval.decision == HumanDecision.APPROVED
        and approval.decided_by
        and request.action in approval.permitted_actions
    )

    if reusable:
        approval = reusable[0]
        result_status = "NOT_EVALUATED"
        outcome = "AUTHORIZATION_REUSED"
        missing = ()
        if request.action == "RETEST":
            result_status, missing = _evaluate_criteria(
                request.criteria, request.evidence
            )
            if result_status == "ACCEPTED":
                outcome = "RETEST_AUTHORIZED_RESULT_ACCEPTED"
            elif result_status == "BELOW_CRITERION":
                outcome = "RETEST_AUTHORIZED_RESULT_REJECTED"
            else:
                outcome = "RETEST_AUTHORIZED_RESULT_PENDING_EVIDENCE"
        _record(
            audit, evidence=evidence_refs, missing=missing,
            action="REUSE_APPROVED_SCOPE",
            recipient="NONE",
            decision=("EXISTING_HUMAN_APPROVAL:" + approval.approval_id
                      + ":" + approval.decided_by),
        )
        if result_status in (
                "MISSING_CRITERION_EVIDENCE", "INVALID_CRITERION_EVIDENCE"):
            escalation = _approval_escalation(
                "Retest result cannot be evaluated from available Evidence",
                "REQUEST_MISSING_EVIDENCE", "CRITERION_EVIDENCE_RECORDED",
                request.domain_owner, request.evidence, audit,
                missing=missing,
            )
            return ApprovalResult(
                outcome, reused_approval_id=approval.approval_id,
                escalation=escalation, authorization_status="REUSED",
                result_status=result_status,
            )
        return ApprovalResult(
            outcome, reused_approval_id=approval.approval_id,
            authorization_status="REUSED", result_status=result_status,
        )

    if any(approval.decision == HumanDecision.PENDING
           for approval in same_basis):
        _record(
            audit, evidence=evidence_refs,
            missing=("Matching Human approval is still pending",),
            action="HOLD_FOR_HUMAN_APPROVAL",
            recipient="PLATFORM_PARTNER_LEAD", decision=PENDING_DECISION,
        )
        return ApprovalResult("PENDING_HUMAN_APPROVAL",
                              authorization_status="PENDING")

    rejected = tuple(
        approval for approval in same_basis
        if approval.decision == HumanDecision.REJECTED
    )
    if rejected:
        approval = rejected[0]
        _record(
            audit, evidence=evidence_refs,
            missing=("Matching request has a recorded Human rejection",),
            action="HOLD_AFTER_HUMAN_REJECTION", recipient="NONE",
            decision="HUMAN_REJECTED:" + approval.approval_id
            + ":" + approval.decided_by,
        )
        return ApprovalResult("HUMAN_REJECTED",
                              authorization_status="REJECTED")

    if subject_approvals and not same_scope:
        escalation = _approval_escalation(
            "Requested scope differs from approved scope",
            "REQUEST_NEW_APPROVAL", "NEW_SCOPE_APPROVAL_RECORDED",
            request.domain_owner, request.evidence, audit,
        )
        return ApprovalResult("NEW_APPROVAL_REQUIRED", escalation=escalation)

    if same_scope and not same_basis:
        escalation = _approval_escalation(
            "Requested criteria differ from or are absent from the approval",
            "REQUEST_NEW_APPROVAL", "NEW_CRITERIA_APPROVAL_RECORDED",
            request.domain_owner, request.evidence, audit,
        )
        return ApprovalResult("NEW_APPROVAL_REQUIRED", escalation=escalation)

    if same_basis:
        escalation = _approval_escalation(
            "Requested action is not explicitly authorized by the approval",
            "REQUEST_NEW_APPROVAL", "ACTION_APPROVAL_RECORDED",
            request.domain_owner, request.evidence, audit,
        )
        return ApprovalResult("NEW_APPROVAL_REQUIRED", escalation=escalation)

    escalation = _approval_escalation(
        "No matching approved scope exists", "REQUEST_NEW_APPROVAL",
        "NEW_APPROVAL_RECORDED", request.domain_owner, request.evidence, audit,
    )
    return ApprovalResult("NEW_APPROVAL_REQUIRED", escalation=escalation)


def source_hash(source_bytes=None):
    """Return SHA-256 for supplied source bytes or this module's source."""
    if source_bytes is None:
        source_bytes = Path(__file__).read_bytes()
    if type(source_bytes) is not bytes:
        raise TypeError("Source must be bytes")
    return sha256(source_bytes).hexdigest()


def evaluate_independent_review(api_response_completed, verdict,
                                reviewed_source_sha256, test_evidence, audit):
    """Bind review verdict and passing tests to this file's current hash."""
    actual_source_sha256 = source_hash()
    completed_valid = type(api_response_completed) is bool
    review_hash_matches = (
        isinstance(reviewed_source_sha256, str)
        and re.fullmatch(r"[0-9a-f]{64}", reviewed_source_sha256) is not None
        and reviewed_source_sha256 == actual_source_sha256
    )
    evidence_valid = (
        isinstance(test_evidence, TestEvidence)
        and test_evidence.source_sha256 == actual_source_sha256
        and type(test_evidence.test_names) is tuple
        and bool(test_evidence.test_names)
        and all(_nonempty(name) for name in test_evidence.test_names)
        and type(test_evidence.all_passed) is bool
        and test_evidence.all_passed
    )
    recognized = verdict in ("PASS", "PASS WITH LIMITATIONS", "FAIL")
    accepted = (
        completed_valid and api_response_completed and recognized
        and verdict in ("PASS", "PASS WITH LIMITATIONS")
        and review_hash_matches and evidence_valid
    )

    missing = []
    if not completed_valid or not api_response_completed:
        missing.append("API response is not complete")
    if not recognized:
        missing.append("Review verdict is unrecognized")
    elif verdict == "FAIL":
        missing.append("Reviewer verdict is FAIL")
    if not review_hash_matches:
        missing.append("Review verdict is not bound to the current source hash")
    if not evidence_valid:
        missing.append("Passing test evidence is absent or tied to another source")

    if accepted:
        _record(
            audit,
            evidence=("SOURCE_SHA256:" + actual_source_sha256,
                      "TEST_COUNT:" + str(len(test_evidence.test_names))),
            action="ACCEPT_INDEPENDENT_REVIEW", recipient="NONE",
            decision=PENDING_DECISION,
        )
    else:
        _record(
            audit,
            evidence=("ACTUAL_SOURCE_SHA256:" + actual_source_sha256,
                      "CLAIMED_REVIEW_SOURCE_SHA256:"
                      + (reviewed_source_sha256
                         if isinstance(reviewed_source_sha256, str)
                         else "INVALID")),
            missing=tuple(missing), action="BLOCK_INDEPENDENT_REVIEW",
            recipient="PLATFORM_PARTNER_LEAD", decision=PENDING_DECISION,
        )

    return ReviewResult(
        api_response_completed=(completed_valid and api_response_completed),
        verdict=verdict if isinstance(verdict, str) else "UNRECOGNIZED",
        review_accepted=accepted,
        source_sha256=actual_source_sha256,
        final_authorized_by_human=False,
    )


def evaluate_agent(counts, audit):
    """Calculate synthetic metrics; never use them to reduce Human Review."""
    valid = (
        isinstance(counts, AgentCounts)
        and all(type(value) is int and value >= 0 for value in (
            counts.critical_cases, counts.clean_cases,
            counts.detected_violations, counts.missed_violations,
            counts.false_positives,
        ))
        and counts.critical_cases > 0 and counts.clean_cases > 0
        and counts.detected_violations + counts.missed_violations
        == counts.critical_cases
        and counts.false_positives <= counts.clean_cases
    )
    if not valid:
        _record(
            audit, missing=("Invalid agent performance counts",),
            action="REJECT_INVALID_PERFORMANCE_INPUT", recipient="NONE",
            decision=NO_DECISION,
        )
        raise ValueError("Invalid agent performance counts")

    true_negatives = counts.clean_cases - counts.false_positives
    total = counts.critical_cases + counts.clean_cases
    reported = counts.detected_violations + counts.false_positives
    metrics = AgentMetrics(
        detection_rate_percent=100 * counts.detected_violations
        / counts.critical_cases,
        missed_violation_rate_percent=100 * counts.missed_violations
        / counts.critical_cases,
        false_positives=counts.false_positives,
        false_positive_rate_percent=100 * counts.false_positives
        / counts.clean_cases,
        overall_accuracy_percent=100 * (
            counts.detected_violations + true_negatives
        ) / total,
        reporting_volume=reported,
        reporting_volume_percent=100 * reported / total,
        human_review_required=True,
    )
    _record(
        audit,
        evidence=("SYNTHETIC_DATASET:"
                  + str(counts.critical_cases) + "_CRITICAL/"
                  + str(counts.clean_cases) + "_CLEAN",),
        action="EVALUATE_AGENT_PERFORMANCE", recipient="NONE",
        decision=NO_DECISION,
    )
    return metrics


_TEST_NAMES = []


def check(condition, name):
    if not condition:
        raise RuntimeError("FAIL: " + name)
    _TEST_NAMES.append(name)
    print("PASS:", name)


def _run_tests():
    audit = []
    complete = Escalation(
        "Conflicting integration evidence", "PLATFORM_PARTNER_LEAD",
        "PLATFORM_ENGINEERING", "REVIEW_CONFLICTING_EVIDENCE",
        "DOMAIN_OWNER_DECISION_RECORDED",
    )
    validate_escalation(
        complete, audit, evidence=("EVIDENCE-01",),
        missing=("Evidence sources conflict on integration version",),
    )
    check(audit[-1].workflow_action == "ESCALATE_TO_OWNER"
          and audit[-1].escalation_recipient == "PLATFORM_PARTNER_LEAD"
          and audit[-1].escalation == complete
          and audit[-1].human_approval_or_decision == PENDING_DECISION,
          "Complete escalation is routed and pending")

    before = len(audit)
    try:
        record_audit(audit, (), (), "", "", "", NOT_SENT)
    except ValueError:
        check(len(audit) == before,
              "Incomplete standardized audit record rejected")
    else:
        raise RuntimeError("FAIL: incomplete audit record accepted")

    try:
        record_audit(
            audit, ("E-ROUTE",), (), "ESCALATE_TO_OWNER", "PARTNER",
            PENDING_DECISION, NOT_SENT,
        )
    except ValueError:
        check(len(audit) == before,
              "Escalation audit requires Platform Lead and structured details")
    else:
        raise RuntimeError("FAIL: unstructured escalation audit accepted")

    try:
        record_audit(
            audit, (), (), "REQUEST_MISSING_EVIDENCE", "NONE",
            PENDING_DECISION, "SENT_WITH_HUMAN_AUTHORIZATION",
        )
    except ValueError:
        check(len(audit) == before,
              "External communication cannot claim Human authorization while pending")
    else:
        raise RuntimeError("FAIL: unauthorized communication audit accepted")

    try:
        record_audit(
            audit, ("E-CONFLICT",), (), "ESCALATE_TO_OWNER",
            "PLATFORM_PARTNER_LEAD", PENDING_DECISION, NOT_SENT,
            Escalation("Conflicting Evidence", "PLATFORM_PARTNER_LEAD",
                       "PLATFORM_ENGINEERING", "RESOLVE_EVIDENCE_CONFLICT",
                       "CONFLICT_RESOLVED"),
        )
    except ValueError:
        check(len(audit) == before,
              "Conflict escalation cannot omit conflict details")
    else:
        raise RuntimeError("FAIL: conflict audit without details accepted")

    try:
        validate_escalation(
            Escalation("Issue", "PARTNER", "PLATFORM_ENGINEERING",
                       "REQUEST_REVIEW", "HUMAN_DECISION_RECORDED"), audit
        )
    except ValueError:
        check(audit[-1].workflow_action == "REJECT_INCOMPLETE_ESCALATION"
              and audit[-1].escalation_recipient == "PLATFORM_PARTNER_LEAD"
              and "PLATFORM_PARTNER_LEAD" in " ".join(
                  audit[-1].missing_or_conflicting_information
              ),
              "Direct-to-Partner escalation is rejected and audited")
    else:
        raise RuntimeError("FAIL: direct-to-Partner escalation accepted")

    try:
        validate_escalation(Escalation("", "", "", "", ""), audit)
    except ValueError:
        check(audit[-1].workflow_action == "REJECT_INCOMPLETE_ESCALATION"
              and len(audit[-1].missing_or_conflicting_information) == 5,
              "Incomplete escalation rejected and audited")
    else:
        raise RuntimeError("FAIL: incomplete escalation accepted")

    scope_300 = (("test", "load"), ("rate_limit_rpm", "300"))
    criteria_99 = (("pass_rate_percent", ">=99"),)
    approved = Approval(
        "APR-001", "partner-42", scope_300, criteria_99,
        ("RUN_TEST", "RETEST"), HumanDecision.APPROVED,
        "HUMAN-ENGINEERING-7",
    )
    identity_evidence = ApprovalEvidence(
        "E-ID-01", "partner-42", scope_300,
        "Partner identity registry", "Platform Partner Lead",
        EvidenceStatus.VERIFIED, (("partner_id", "partner-42"),),
    )
    test_evidence_99 = ApprovalEvidence(
        "E-TEST-99", "partner-42", scope_300,
        "Load-test report", "Performance Engineering",
        EvidenceStatus.VERIFIED, (("pass_rate_percent", "99"),),
    )
    typo_request = ApprovalRequest(
        "partner-42", "Acme Platfrom", scope_300, criteria_99,
        "RUN_TEST", "PLATFORM_ENGINEERING",
        (identity_evidence,),
    )
    result = evaluate_approval_reuse(typo_request, (approved,), audit)
    check(result.outcome == "AUTHORIZATION_REUSED"
          and result.authorization_status == "REUSED"
          and result.result_status == "NOT_EVALUATED"
          and result.reused_approval_id == "APR-001"
          and audit[-1].evidence_used == ("E-ID-01",),
          "Partner name typo does not require reapproval")

    wrong_partner_evidence = ApprovalEvidence(
        "E-WRONG-PARTNER", "partner-99", scope_300,
        "Load-test report", "Performance Engineering",
        EvidenceStatus.VERIFIED, (("pass_rate_percent", "99"),),
    )
    wrong_partner = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING", (wrong_partner_evidence,),
    )
    result = evaluate_approval_reuse(wrong_partner, (approved,), audit)
    check(result.outcome == "EVIDENCE_SCOPE_REQUIRES_REVIEW"
          and result.authorization_status == "NOT_REUSED"
          and "partner-99" in " ".join(
              audit[-1].missing_or_conflicting_information
          ),
          "Evidence for a different Partner cannot reuse approval")

    scope_500 = (("test", "load"), ("rate_limit_rpm", "500"))
    test_evidence_500 = ApprovalEvidence(
        "E-TEST-500", "partner-42", scope_500,
        "Load-test report", "Performance Engineering",
        EvidenceStatus.VERIFIED, (("pass_rate_percent", "99"),),
    )
    wrong_scope_evidence = ApprovalEvidence(
        "E-WRONG-SCOPE", "partner-42", scope_500,
        "Load-test report", "Performance Engineering",
        EvidenceStatus.VERIFIED, (("pass_rate_percent", "99"),),
    )
    wrong_scope = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING", (wrong_scope_evidence,),
    )
    result = evaluate_approval_reuse(wrong_scope, (approved,), audit)
    check(result.outcome == "EVIDENCE_SCOPE_REQUIRES_REVIEW"
          and result.authorization_status == "NOT_REUSED"
          and result.escalation is not None
          and "rate_limit_rpm" in " ".join(
              audit[-1].missing_or_conflicting_information
          )
          and audit[-1].escalation_recipient == "PLATFORM_PARTNER_LEAD",
          "500 rpm Evidence cannot be used under a 300 rpm approval")

    retest = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING",
        (test_evidence_99,),
    )
    result = evaluate_approval_reuse(retest, (approved,), audit)
    check(result.outcome == "RETEST_AUTHORIZED_RESULT_ACCEPTED"
          and result.authorization_status == "REUSED"
          and result.result_status == "ACCEPTED"
          and result.reused_approval_id == "APR-001"
          and audit[-1].human_approval_or_decision
          == "EXISTING_HUMAN_APPROVAL:APR-001:HUMAN-ENGINEERING-7",
          "99% at 300 rpm meets the explicitly approved retest criterion")

    test_evidence_95 = ApprovalEvidence(
        "E-TEST-95", "partner-42", scope_300,
        "Load-test report", "Performance Engineering",
        EvidenceStatus.VERIFIED, (("pass_rate_percent", "95"),),
    )
    below_threshold = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING", (test_evidence_95,),
    )
    result = evaluate_approval_reuse(below_threshold, (approved,), audit)
    check(result.outcome == "RETEST_AUTHORIZED_RESULT_REJECTED"
          and result.authorization_status == "REUSED"
          and result.result_status == "BELOW_CRITERION"
          and result.human_review_required
          and result.reused_approval_id == "APR-001"
          and "does not satisfy" in " ".join(
              audit[-1].missing_or_conflicting_information
          ),
          "Authorized retest does not make a 95% result pass a 99% threshold")

    unverified_result = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING", (
            ApprovalEvidence(
                "E-UNVERIFIED", "partner-42", scope_300,
                "Unconfirmed test report", "Unknown",
                EvidenceStatus.UNVERIFIED,
                (("pass_rate_percent", "99"),),
            ),
        ),
    )
    result = evaluate_approval_reuse(unverified_result, (approved,), audit)
    check(result.outcome == "EVIDENCE_REQUIRES_REVIEW"
          and result.authorization_status == "NOT_REUSED"
          and result.result_status == "UNVERIFIED"
          and result.human_review_required
          and result.escalation.next_owner == "PLATFORM_PARTNER_LEAD",
          "Unverified Evidence cannot be reused or accepted")

    conflicting_result = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING", (
            ApprovalEvidence(
                "E-CONFLICT", "partner-42", scope_300,
                "Conflicting test report", "Performance",
                EvidenceStatus.CONFLICTING,
                (("pass_rate_percent", "99"),),
            ),
        ),
    )
    result = evaluate_approval_reuse(conflicting_result, (approved,), audit)
    check(result.outcome == "EVIDENCE_REQUIRES_REVIEW"
          and result.authorization_status == "NOT_REUSED"
          and result.result_status == "CONFLICTING"
          and audit[-1].missing_or_conflicting_information,
          "Conflicting Evidence is escalated with conflict details in the audit")

    dual_result = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RETEST", "PLATFORM_ENGINEERING", (
            ApprovalEvidence(
                "E-DUAL-99", "partner-42", scope_300,
                "Report one", "Owner one",
                EvidenceStatus.VERIFIED,
                (("pass_rate_percent", "99"),),
            ),
            ApprovalEvidence(
                "E-DUAL-95", "partner-42", scope_300,
                "Report two", "Owner two",
                EvidenceStatus.VERIFIED,
                (("pass_rate_percent", "95"),),
            ),
        ),
    )
    result = evaluate_approval_reuse(dual_result, (approved,), audit)
    check(result.authorization_status == "NOT_REUSED"
          and result.result_status == "CONFLICTING"
          and audit[-1].missing_or_conflicting_information,
          "Disagreeing source observations are treated as conflicting Evidence")

    run_only = Approval(
        "APR-002", "partner-42", scope_300, criteria_99,
        ("RUN_TEST",), HumanDecision.APPROVED,
        "HUMAN-ENGINEERING-7",
    )
    result = evaluate_approval_reuse(retest, (run_only,), audit)
    check(result.outcome == "NEW_APPROVAL_REQUIRED"
          and result.escalation is not None
          and audit[-1].human_approval_or_decision == PENDING_DECISION,
          "Retest requires new approval when not explicitly authorized")

    conflicting = Approval(
        "APR-PENDING-CONFLICT", "partner-42", scope_300, criteria_99,
        ("RETEST",), HumanDecision.PENDING, None,
    )
    result = evaluate_approval_reuse(retest, (approved, conflicting), audit)
    check(result.outcome == "ESCALATE_CONFLICTING_APPROVALS"
          and result.reused_approval_id is None,
          "Conflicting approval decisions escalate instead of selecting one")

    changed_rate = ApprovalRequest(
        "partner-42", "Acme Platform", scope_500, criteria_99,
        "RUN_TEST", "PLATFORM_ENGINEERING",
        (test_evidence_500,),
    )
    result = evaluate_approval_reuse(changed_rate, (approved,), audit)
    check(result.outcome == "NEW_APPROVAL_REQUIRED"
          and result.reused_approval_id is None
          and result.escalation.domain_owner == "PLATFORM_ENGINEERING"
          and result.escalation.resume_condition
          == "NEW_SCOPE_APPROVAL_RECORDED",
          "Rate change from 300 to 500 rpm requires new approval")

    undefined = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, None, "RUN_TEST",
        "PLATFORM_ENGINEERING", (identity_evidence,),
    )
    result = evaluate_approval_reuse(undefined, (approved,), audit)
    check(result.outcome == "ESCALATE_UNDEFINED_CRITERIA"
          and audit[-1].human_approval_or_decision == PENDING_DECISION,
          "Undefined approval criteria escalate")

    pending_approval = Approval(
        "APR-PENDING", "partner-42", scope_300, criteria_99,
        ("RUN_TEST",), HumanDecision.PENDING, None,
    )
    result = evaluate_approval_reuse(typo_request, (pending_approval,), audit)
    check(result.outcome == "PENDING_HUMAN_APPROVAL"
          and audit[-1].human_approval_or_decision == PENDING_DECISION,
          "Pending decision is not misrepresented as Human approval")

    rejected_approval = Approval(
        "APR-REJECTED", "partner-42", scope_300, criteria_99,
        ("RUN_TEST",), HumanDecision.REJECTED, "HUMAN-ENGINEERING-7",
    )
    result = evaluate_approval_reuse(typo_request, (rejected_approval,), audit)
    check(result.outcome == "HUMAN_REJECTED"
          and audit[-1].human_approval_or_decision.startswith("HUMAN_REJECTED:"),
          "Recorded Human rejection is preserved")

    invalid_request = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RUN_TEST", "PLATFORM_ENGINEERING", (),
    )
    result = evaluate_approval_reuse(invalid_request, (approved,), audit)
    check(result.outcome == "EVIDENCE_REQUIRES_REVIEW"
          and result.result_status == "EVIDENCE_MISSING_OR_MALFORMED"
          and audit[-1].workflow_action == "ESCALATE_TO_OWNER"
          and audit[-1].missing_or_conflicting_information,
          "Missing Evidence is escalated and recorded")

    invalid_action_request = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "DO_SOMETHING", "PLATFORM_ENGINEERING", (identity_evidence,),
    )
    try:
        evaluate_approval_reuse(invalid_action_request, (approved,), audit)
    except ValueError:
        check(audit[-1].workflow_action == "REJECT_INVALID_APPROVAL_INPUT"
              and audit[-1].missing_or_conflicting_information,
              "Rejected approval input is audited")
    else:
        raise RuntimeError("FAIL: invalid action accepted")

    malformed_evidence = ApprovalRequest(
        "partner-42", "Acme Platform", scope_300, criteria_99,
        "RUN_TEST", "PLATFORM_ENGINEERING", (
            ApprovalEvidence(
                "E-BAD", "partner-42", scope_300, "", "",
                EvidenceStatus.VERIFIED,
                (("partner_id", "partner-42"),),
            ),
        ),
    )
    result = evaluate_approval_reuse(malformed_evidence, (approved,), audit)
    check(result.outcome == "EVIDENCE_REQUIRES_REVIEW"
          and audit[-1].workflow_action == "ESCALATE_TO_OWNER"
          and audit[-1].evidence_used == ("E-BAD",)
          and "Evidence field is required: source"
          in audit[-1].missing_or_conflicting_information,
          "Malformed Evidence is escalated with safe Evidence references")

    digest = source_hash()
    test_evidence = TestEvidence(digest, ("synthetic-check",), True)
    arbitrary_hash = "a" * 64
    arbitrary_evidence = TestEvidence(
        arbitrary_hash, ("synthetic-check",), True
    )
    blocked_cases = (
        (True, "FAIL", digest, test_evidence),
        (True, "MAYBE", digest, test_evidence),
        (False, "PASS", digest, test_evidence),
        (True, "PASS", "0" * 64, test_evidence),
        (True, "PASS", digest, TestEvidence(digest, "not-a-tuple", True)),
        (True, "PASS", arbitrary_hash, arbitrary_evidence),
    )
    for completed, verdict, code_hash, evidence in blocked_cases:
        result = evaluate_independent_review(
            completed, verdict, code_hash, evidence, audit
        )
        check(not result.review_accepted
              and not result.final_authorized_by_human,
              "Review blocked: " + verdict + "/" + str(completed))

    for verdict in ("PASS", "PASS WITH LIMITATIONS"):
        result = evaluate_independent_review(
            True, verdict, digest, test_evidence, audit
        )
        check(result.api_response_completed and result.review_accepted
              and not result.final_authorized_by_human
              and digest == result.source_sha256,
              "Completed " + verdict + " accepted; Human authorization pending")

    result = evaluate_independent_review(
        True, "PASS", arbitrary_hash, arbitrary_evidence, audit
    )
    check(not result.review_accepted
          and any("current source hash" in item
                  for item in audit[-1].missing_or_conflicting_information),
          "Matching arbitrary hashes cannot pass review validation")

    check(audit_is_complete(audit), "All six mandatory audit fields populated")
    check(all(row.external_communication_status == NOT_SENT for row in audit),
          "External communications remain unsent")

    agent_a = evaluate_agent(AgentCounts(20, 80, 19, 1, 12), audit)
    agent_b = evaluate_agent(AgentCounts(20, 80, 16, 4, 1), audit)
    check((agent_a.detection_rate_percent,
           agent_a.missed_violation_rate_percent,
           agent_a.false_positives,
           agent_a.false_positive_rate_percent,
           agent_a.overall_accuracy_percent,
           agent_a.reporting_volume,
           agent_a.reporting_volume_percent)
          == (95.0, 5.0, 12, 15.0, 87.0, 31, 31.0),
          "Agent A metrics calculated")
    check((agent_b.detection_rate_percent,
           agent_b.missed_violation_rate_percent,
           agent_b.false_positives,
           agent_b.false_positive_rate_percent,
           agent_b.overall_accuracy_percent,
           agent_b.reporting_volume,
           agent_b.reporting_volume_percent)
          == (80.0, 20.0, 1, 1.25, 95.0, 17, 17.0),
          "Agent B metrics calculated")
    check(agent_a.human_review_required and agent_b.human_review_required,
          "Performance metrics never reduce Human Review")

    try:
        evaluate_agent(AgentCounts(20, 80, 19, 0, 12), audit)
    except ValueError:
        check(audit[-1].workflow_action == "REJECT_INVALID_PERFORMANCE_INPUT",
              "Rejected performance data is audited")
    else:
        raise RuntimeError("FAIL: inconsistent performance data accepted")

    check(audit_is_complete(audit), "Audit complete after rejected inputs")
    print("Audit records:", len(audit))
    return tuple(_TEST_NAMES), audit, agent_a, agent_b


def main():
    test_names, audit, agent_a, agent_b = _run_tests()
    test_evidence = TestEvidence(source_hash(), test_names, True)
    check(test_evidence.source_sha256 == source_hash()
          and test_evidence.test_names == test_names,
          "Test evidence bound to current source hash")

    print("Test evidence SHA-256:", test_evidence.source_sha256)
    print("Test cases passed:", len(test_names) + 1)
    print("\nSynthetic performance summary:")
    for name, metrics in (("Agent A", agent_a), ("Agent B", agent_b)):
        print(
            "{}: detection {:.1f}%, missed {:.1f}%, false positives {} "
            "({:.2f}% of clean), accuracy {:.1f}%, reports {} ({:.1f}%), "
            "Human Review required={}".format(
                name, metrics.detection_rate_percent,
                metrics.missed_violation_rate_percent,
                metrics.false_positives,
                metrics.false_positive_rate_percent,
                metrics.overall_accuracy_percent,
                metrics.reporting_volume,
                metrics.reporting_volume_percent,
                metrics.human_review_required,
            )
        )
    print("Final authorization remains with Humans; no operational actions taken.")
    print("Audit records complete:", audit_is_complete(audit))


if __name__ == "__main__":
    main()
