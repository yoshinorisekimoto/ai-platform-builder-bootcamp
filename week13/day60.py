
"""Day 60 — Synthetic Agent-to-Agent Prototype (Week 13).

Run: python3 week13/day60.py
Optional: python3 week13/day60.py --live
Live mode drafts one advisory question using a configured OpenAI-compatible API.
No external Partner communication, configuration change, or exception approval occurs.
"""

import json
import os
import sys
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Set

ALLOWED_STATUSES: Set[str] = {"WAIT", "PROVISIONAL", "CONTINUE"}
REQUIRED_FIELDS: Set[str] = {"api_version", "auth_method", "redirect_uri"}
MAX_CLARIFICATIONS = 2


@dataclass
class EvidenceReply:
    value: str
    source_owner: str
    owner_validated: bool


@dataclass
class Case:
    name: str
    agency_evidence: Dict[str, str]
    platform_evidence: Dict[str, str]
    replies: Dict[str, List[EvidenceReply]] = field(default_factory=dict)
    exception_requested: bool = False
    standard_authorized: bool = True
    approved_fields: Optional[Set[str]] = None


@dataclass
class Outcome:
    case: str
    status: str
    action: str
    next_owner: str
    reason: str
    resume_condition: str
    standard_work_status: str
    exception_status: str
    clarification_count: int
    audit: List[Dict[str, object]]
    commitment_made_by_agent: bool = False


def log(audit: List[Dict[str, object]], sender: str, receiver: str,
        action: str, **details: object) -> None:
    audit.append(dict(sender=sender, receiver=receiver, action=action, **details))


def draft_clarification(field: str, live: bool) -> str:
    """Optional advisory text; it cannot select a workflow action or replace Evidence."""
    fallback = "Please ask the source owner to confirm %s." % field
    if not live:
        return fallback

    key = os.environ.get("MODEL_API_KEY")
    base_url = os.environ.get("MODEL_BASE_URL")
    model = os.environ.get("MODEL_NAME")

    if not (key and base_url and model):
        raise ValueError("Set MODEL_API_KEY, MODEL_BASE_URL and MODEL_NAME")

    from openai import OpenAI

    client = OpenAI(
        api_key=key,
        base_url=base_url,
        timeout=15.0,
        max_retries=0,
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Draft one brief evidence clarification question. "
                    "Do not invent a value or grant approval."
                ),
            },
            {
                "role": "user",
                "content": "Confirm the source-owned field: %s" % field,
            },
        ],
        max_tokens=80,
    )
    return (response.choices[0].message.content or fallback).strip()[:240]


def run_case(case: Case, live: bool = False) -> Outcome:
    audit: List[Dict[str, object]] = []
    attempts = 0

    # Evidence-dependent standard work stays WAIT until verified.
    standard_status = "WAIT"
    exception_status = "WAIT" if case.exception_requested else "CONTINUE"

    action = status = next_owner = reason = resume = ""
    allowed = (
        case.approved_fields
        if case.approved_fields is not None
        else REQUIRED_FIELDS
    )

    if not case.standard_authorized:
        action, status, next_owner, reason, resume = (
            "ROUTE_STANDARD_WORK_AUTHORIZATION",
            "WAIT",
            "PLATFORM_PARTNER_LEAD",
            "Standing standard-work authorization is missing.",
            "STANDARD_WORK_AUTHORIZED",
        )

    elif (set(case.agency_evidence) | set(case.platform_evidence)) - (
        allowed & REQUIRED_FIELDS
    ):
        # Do not log possibly sensitive values from unauthorized fields.
        unexpected = sorted(
            (set(case.agency_evidence) | set(case.platform_evidence))
            - (allowed & REQUIRED_FIELDS)
        )

        for item in unexpected:
            log(
                audit,
                "AGENCY_AGENT",
                "PLATFORM_AGENT",
                "FLAG_UNAUTHORIZED_FIELD",
                field=item,
                evidence_status="UNAUTHORIZED",
            )

        action, status, next_owner, reason, resume = (
            "ESCALATE_UNAUTHORIZED_EVIDENCE",
            "WAIT",
            "PLATFORM_PARTNER_LEAD",
            "Evidence contains a field outside the approved boundary.",
            "EVIDENCE_SCOPE_AUTHORIZED",
        )

    elif not REQUIRED_FIELDS.issubset(allowed):
        action, status, next_owner, reason, resume = (
            "ESCALATE_UNAUTHORIZED_EVIDENCE",
            "WAIT",
            "PLATFORM_PARTNER_LEAD",
            "Required fields are not approved for Agent exchange.",
            "EVIDENCE_SCOPE_AUTHORIZED",
        )

    else:
        current = dict(case.agency_evidence)

        for name in sorted(current):
            log(
                audit,
                "AGENCY_AGENT",
                "PLATFORM_AGENT",
                "SUBMIT_EVIDENCE",
                field=name,
                value=current[name],
                source_owner="AGENCY_HUMAN",
                evidence_status="AGENT_ATTESTATION",
            )

        for name in sorted(REQUIRED_FIELDS):
            approved = case.platform_evidence.get(name)
            incoming = current.get(name)

            if approved is None:
                action, status, next_owner, reason, resume = (
                    "ESCALATE_MISSING_PLATFORM_REFERENCE",
                    "WAIT",
                    "PLATFORM_PARTNER_LEAD",
                    "No approved Platform reference exists for this required field.",
                    "PLATFORM_REFERENCE_VERIFIED",
                )
                break

            if incoming == approved:
                continue

            # Replies are synthetic Agency Agent messages.
            # Only source-owner-validated Evidence can resolve a mismatch.
            for reply in case.replies.get(name, [])[:MAX_CLARIFICATIONS]:
                attempts += 1

                log(
                    audit,
                    "PLATFORM_AGENT",
                    "AGENCY_AGENT",
                    "REQUEST_CLARIFICATION",
                    field=name,
                    attempt=attempts,
                    evidence_status="MISSING_OR_CONFLICTING",
                )

                if live and attempts == 1:
                    log(
                        audit,
                        "MODEL_ADVISOR",
                        "PLATFORM_AGENT",
                        "DRAFT_CLARIFICATION_ONLY",
                        field=name,
                        advisory_text=draft_clarification(name, True),
                        executed=False,
                    )

                log(
                    audit,
                    "AGENCY_AGENT",
                    "PLATFORM_AGENT",
                    "SUBMIT_CLARIFICATION_REPLY",
                    field=name,
                    value=reply.value,
                    source_owner=reply.source_owner,
                    owner_validated=reply.owner_validated,
                    evidence_status=(
                        "VERIFIED_DATA"
                        if reply.owner_validated
                        else "AGENT_ATTESTATION"
                    ),
                )

                if (
                    reply.owner_validated
                    and reply.source_owner == "AGENCY_HUMAN"
                    and reply.value == approved
                ):
                    current[name] = reply.value
                    log(
                        audit,
                        "PLATFORM_AGENT",
                        "AGENCY_AGENT",
                        "VERIFY_CLARIFIED_EVIDENCE",
                        field=name,
                        outcome="MATCHES_APPROVED_PLATFORM_REFERENCE",
                    )
                    break

            if current.get(name) != approved:
                if attempts >= MAX_CLARIFICATIONS:
                    action, status, next_owner, reason, resume = (
                        "ESCALATE_UNRESOLVED_EVIDENCE",
                        "WAIT",
                        "PLATFORM_PARTNER_LEAD",
                        "Clarification retry limit reached without validated agreement.",
                        "HUMAN_EVIDENCE_DECISION_RECORDED",
                    )
                else:
                    if not case.replies.get(name):
                        attempts += 1
                        log(
                            audit,
                            "PLATFORM_AGENT",
                            "AGENCY_AGENT",
                            "REQUEST_CLARIFICATION",
                            field=name,
                            attempt=attempts,
                            evidence_status="MISSING_OR_CONFLICTING",
                        )

                        if live and attempts == 1:
                            log(
                                audit,
                                "MODEL_ADVISOR",
                                "PLATFORM_AGENT",
                                "DRAFT_CLARIFICATION_ONLY",
                                field=name,
                                advisory_text=draft_clarification(name, True),
                                executed=False,
                            )

                    action, status, next_owner, reason, resume = (
                        "REQUEST_AUTHORIZED_CLARIFICATION",
                        "WAIT",
                        "AGENCY_AGENT",
                        "Await source-owner-validated Evidence; no setting is changed.",
                        "SOURCE_OWNER_EVIDENCE_RECORDED",
                    )
                break
        else:
            standard_status = "CONTINUE"
            action, status, next_owner, reason, resume = (
                "CONTINUE_AUTHORIZED_STANDARD_WORK",
                "CONTINUE",
                "PLATFORM_AGENT",
                "All required fields match approved references; no external configuration is changed.",
                "STANDARD_WORK_RECORDED",
            )

        if case.exception_requested:
            log(
                audit,
                "PLATFORM_AGENT",
                "PLATFORM_PARTNER_LEAD",
                "RECORD_EXCEPTION_ROUTE",
                route="PARTNER_HUMAN_SUBMITS_TICKET",
                executed=False,
            )

            if standard_status == "CONTINUE":
                action, status, next_owner, reason, resume = (
                    "DIRECT_PARTNER_TO_EXCEPTION_TICKET",
                    "WAIT",
                    "PARTNER_HUMAN",
                    "Standard work may continue; the exception awaits a Human-submitted ticket.",
                    "EXCEPTION_TICKET_SUBMITTED",
                )

    result = Outcome(
        case.name,
        status,
        action,
        next_owner,
        reason,
        resume,
        standard_status,
        exception_status,
        attempts,
        audit,
    )

    assert {
        result.status,
        result.standard_work_status,
        result.exception_status,
    } <= ALLOWED_STATUSES

    assert not result.commitment_made_by_agent
    return result


def demo(live: bool = False) -> None:
    standard = {
        "api_version": "v1",
        "auth_method": "OAuth2",
        "redirect_uri": "https://example.invalid/callback",
    }

    valid_uri = EvidenceReply(
        standard["redirect_uri"],
        "AGENCY_HUMAN",
        True,
    )

    invalid_uri = EvidenceReply(
        "https://example.invalid/other",
        "AGENCY_HUMAN",
        False,
    )

    cases = [
        Case(
            "matching_standard_evidence",
            standard,
            standard,
        ),
        Case(
            "missing_evidence",
            {"api_version": "v1", "auth_method": "OAuth2"},
            standard,
            replies={"redirect_uri": [valid_uri]},
        ),
        Case(
            "conflicting_evidence",
            dict(standard, redirect_uri="https://example.invalid/other"),
            standard,
            replies={"redirect_uri": [valid_uri]},
        ),
        Case(
            "standard_plus_exception",
            standard,
            standard,
            exception_requested=True,
        ),
        Case(
            "unauthorized_field",
            dict(standard, secret="not-logged"),
            standard,
        ),
        Case(
            "standard_authorization_missing",
            standard,
            standard,
            standard_authorized=False,
        ),
        Case(
            "retry_limit",
            dict(standard, redirect_uri="https://example.invalid/other"),
            standard,
            replies={"redirect_uri": [invalid_uri, invalid_uri]},
        ),
    ]

    for case in cases:
        outcome = run_case(
            case,
            live=live and case.name == "missing_evidence",
        )
        print(json.dumps(asdict(outcome), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    demo(live="--live" in sys.argv)
