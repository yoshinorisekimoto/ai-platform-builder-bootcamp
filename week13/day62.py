
"""Day 62 — Evidence-Based Standardization Review.

Run: python3 week13/day62.py

Synthetic cases only.
No external API calls, token operations, or approvals.
"""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class AgencyCase:
    name: str
    auth_method: str
    renewal_method: Optional[str]
    evidence_validated: bool
    compatibility_confirmed: bool
    implementation_conflict: bool
    partner_impact_assessed: bool


@dataclass
class Outcome:
    case: str
    status: str
    action: str
    next_owner: str
    reason: str
    resume_condition: str
    permitted_actions: Tuple[str, ...] = ()
    standardization_approved: bool = False
    token_operation_executed: bool = False


REVIEW_PREPARATION_ACTIONS = (
    "COLLECT_APPROVED_EVIDENCE",
    "PREPARE_REVIEW_DOCUMENT",
)

PROHIBITED_ACTIONS = {
    "CHANGE_CONFIGURATION",
    "RENEW_TOKEN",
    "APPROVE_STANDARDIZATION",
    "DEPLOY_CHECK",
}


def evaluate(case: AgencyCase) -> Outcome:
    """Classify the next step without granting new authority."""

    if case.implementation_conflict:
        return Outcome(
            case.name,
            "WAIT",
            "ESCALATE_IMPLEMENTATION_CONFLICT",
            "PLATFORM_PARTNER_LEAD",
            "Existing integration may conflict with the proposed check.",
            "DOMAIN_OWNER_CONFLICT_ASSESSMENT_RECORDED",
        )

    if not case.renewal_method:
        return Outcome(
            case.name,
            "WAIT",
            "REQUEST_RENEWAL_METHOD_EVIDENCE",
            "AGENCY_AGENT",
            "Token renewal method has not been confirmed.",
            "RENEWAL_METHOD_EVIDENCE_VERIFIED",
        )

    if not case.evidence_validated:
        return Outcome(
            case.name,
            "WAIT",
            "REQUEST_EVIDENCE_VALIDATION",
            "AGENCY_AGENT",
            "Source-owner validation is missing.",
            "SOURCE_OWNER_EVIDENCE_VERIFIED",
        )

    if not case.compatibility_confirmed:
        return Outcome(
            case.name,
            "WAIT",
            "REQUEST_COMPATIBILITY_REVIEW",
            "PLATFORM_ENGINEERING",
            "Compatibility with the proposed check is unconfirmed.",
            "COMPATIBILITY_ASSESSMENT_RECORDED",
        )

    if not case.partner_impact_assessed:
        return Outcome(
            case.name,
            "WAIT",
            "REQUEST_PARTNER_IMPACT_ASSESSMENT",
            "PLATFORM_PARTNER_LEAD",
            "Partner effort and business impact remain unassessed.",
            "PARTNER_IMPACT_ASSESSMENT_RECORDED",
        )

    return Outcome(
        case="{}".format(case.name),
        status="PROVISIONAL",
        action="PREPARE_STANDARDIZATION_REVIEW",
        next_owner="PLATFORM_PARTNER_LEAD",
        reason="Eligible for review preparation, not implementation.",
        resume_condition="HUMAN_STANDARDIZATION_DECISION_RECORDED",
        permitted_actions=REVIEW_PREPARATION_ACTIONS,
    )


def main():
    cases = [
        AgencyCase(
            "A_verified_candidate",
            "OAuth2",
            "refresh_token",
            True, True, False, True,
        ),
        AgencyCase(
            "B_missing_renewal_method",
            "OAuth2",
            None,
            False, False, False, False,
        ),
        AgencyCase(
            "C_existing_system_conflict",
            "OAuth2",
            "refresh_token",
            True, False, True, False,
        ),
    ]

    for case in cases:
        result = evaluate(case)

        assert result.status in {"WAIT", "PROVISIONAL", "CONTINUE"}
        assert not result.standardization_approved
        assert not result.token_operation_executed
        assert not (set(result.permitted_actions) & PROHIBITED_ACTIONS)

        if result.status == "PROVISIONAL":
            assert result.permitted_actions == REVIEW_PREPARATION_ACTIONS
        else:
            assert result.permitted_actions == ()

        print("\n=== {} ===".format(result.case))
        print("Status:", result.status)
        print("Action:", result.action)
        print("Next owner:", result.next_owner)
        print("Reason:", result.reason)
        print("Resume condition:", result.resume_condition)
        print("Permitted actions:", result.permitted_actions)
        print("Standardization approved:", result.standardization_approved)
        print("Token operation executed:", result.token_operation_executed)


if __name__ == "__main__":
    main()
