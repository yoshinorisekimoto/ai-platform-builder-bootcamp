
"""Day 63 - Scoped approvals and domain holds (synthetic simulation).

Run: python3 week13/day63.py
No external APIs, identities, configuration changes, or deployments.
Domain owner names are unauthenticated test placeholders.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Request:
    agency: str
    action: str
    environment: str


@dataclass
class AuthorizationState:
    # Test data only: not an authenticated, protected approval store.
    approvals: dict = field(default_factory=dict)
    active_holds: set = field(default_factory=set)


@dataclass(frozen=True)
class Result:
    status: str
    reason: str
    next_owner: str


APPROVED_ACTIONS = {
    ("COLLECT_APPROVED_EVIDENCE", "test"),
    ("PREPARE_REVIEW_DOCUMENT", "test"),
    ("UPDATE_TOKEN_CONFIGURATION", "test"),
}

REQUIRED_OWNERS = {
    "UPDATE_TOKEN_CONFIGURATION": {
        "PLATFORM_ENGINEERING",
        "PLATFORM_PARTNER_LEAD",
    }
}

DOMAIN_OWNERS = {
    "PLATFORM_SECURITY",
    "PLATFORM_ENGINEERING",
    "PLATFORM_PARTNER_LEAD",
}


def request_key(request):
    return (request.agency, request.action, request.environment)


def authorize(request, state):
    """Check the boundary, active holds, and scoped approvals."""
    if (request.action, request.environment) not in APPROVED_ACTIONS:
        return Result(
            "DENIED",
            "Outside the approved Delegation Boundary.",
            "PLATFORM_PARTNER_LEAD",
        )

    if state.active_holds:
        return Result(
            "HOLD",
            "Active hold: " + ", ".join(sorted(state.active_holds)),
            "PLATFORM_PARTNER_LEAD",
        )

    required = REQUIRED_OWNERS.get(request.action, set())
    approved = state.approvals.get(request_key(request), set())
    missing = required - approved

    if missing:
        return Result(
            "WAIT",
            "Missing approval: " + ", ".join(sorted(missing)),
            "PLATFORM_PARTNER_LEAD",
        )

    return Result(
        "AUTHORIZED",
        "Current authorization conditions satisfied.",
        "PLATFORM_AGENT",
    )


def execute_action(request, state):
    """Require authorization before any simulated execution."""
    decision = authorize(request, state)

    if decision.status != "AUTHORIZED":
        return decision

    return Result(
        "SIMULATED",
        "Authorized simulation only; no external action executed.",
        "PLATFORM_AGENT",
    )


def place_hold(state, owner):
    """A new hold invalidates all previous simulated approvals."""
    if owner not in DOMAIN_OWNERS:
        return False

    state.active_holds.add(owner)
    state.approvals.clear()
    return True


def clear_hold(state, owner):
    """Match the hold's domain name (no identity authentication)."""
    if owner not in DOMAIN_OWNERS or owner not in state.active_holds:
        return False

    state.active_holds.remove(owner)
    return True


def record_approval(state, request, owner):
    """Record approval for one Agency, action, and environment."""
    if owner not in DOMAIN_OWNERS or state.active_holds:
        return False

    if (request.action, request.environment) not in APPROVED_ACTIONS:
        return False

    if owner not in REQUIRED_OWNERS.get(request.action, set()):
        return False

    state.approvals.setdefault(request_key(request), set()).add(owner)
    return True


def require(condition, message):
    """Check test results even when Python runs with -O."""
    if not condition:
        raise RuntimeError("TEST FAILED: " + message)


def expect(name, request, state, expected):
    outcome = execute_action(request, state)

    require(
        outcome.status == expected,
        f"{name}: expected {expected}, got {outcome.status}",
    )

    print(f"{name}: {outcome.status} / PASS")


def main():
    req_a = Request(
        "Agency_A", "UPDATE_TOKEN_CONFIGURATION", "test"
    )
    req_b = Request(
        "Agency_B", "UPDATE_TOKEN_CONFIGURATION", "test"
    )
    state = AuthorizationState()

    # Q1 - Outside the approved Delegation Boundary.
    expect(
        "Q1_OUTSIDE_BOUNDARY",
        Request("Agency_A", "DELETE_PARTNER_DATA", "test"),
        state,
        "DENIED",
    )

    # Q2 - Authorization is checked inside the execution path.
    expect("Q2_MANDATORY_GATE", req_a, state, "WAIT")

    # Approvals are scoped to Agency A.
    require(
        record_approval(state, req_a, "PLATFORM_ENGINEERING"),
        "Engineering approval failed",
    )
    require(
        record_approval(state, req_a, "PLATFORM_PARTNER_LEAD"),
        "Partner Lead approval failed",
    )
    expect("SCOPED_APPROVAL_A", req_a, state, "SIMULATED")
    expect("CROSS_AGENCY_REUSE_DENIED", req_b, state, "WAIT")

    # Q3 - Engineering places a hold.
    require(
        place_hold(state, "PLATFORM_ENGINEERING"),
        "Engineering hold placement failed",
    )
    expect("Q3_ENGINEERING_HOLD", req_a, state, "HOLD")

    # New approvals cannot be recorded during a hold.
    require(
        not record_approval(
            state, req_a, "PLATFORM_ENGINEERING"
        ),
        "Approval was accepted during hold",
    )
    print("APPROVAL_DURING_HOLD_REJECTED: PASS")

    # Unknown owners cannot approve or place holds.
    require(
        not place_hold(state, "UNKNOWN_OWNER"),
        "Unknown owner placed hold",
    )
    require(
        not record_approval(state, req_a, "UNKNOWN_OWNER"),
        "Unknown owner approved",
    )
    print("UNKNOWN_OWNER_REJECTED: PASS")

    # Two domains issue holds. Clearing one is not enough.
    require(
        place_hold(state, "PLATFORM_SECURITY"),
        "Security hold placement failed",
    )
    require(
        clear_hold(state, "PLATFORM_ENGINEERING"),
        "Engineering hold clearance failed",
    )
    expect(
        "OVERLAPPING_HOLDS_SECURITY_REMAINS",
        req_a,
        state,
        "HOLD",
    )

    # Partner Lead cannot clear another domain's hold.
    require(
        not clear_hold(state, "PLATFORM_PARTNER_LEAD"),
        "Partner Lead cleared another domain hold",
    )
    require(
        clear_hold(state, "PLATFORM_SECURITY"),
        "Security clearance failed",
    )

    # Old approvals cannot be reused.
    expect("Q3_AFTER_HOLD_CLEARANCE", req_a, state, "WAIT")

    # Record fresh simulated approvals.
    require(
        record_approval(state, req_a, "PLATFORM_ENGINEERING"),
        "Fresh Engineering approval failed",
    )
    require(
        record_approval(state, req_a, "PLATFORM_PARTNER_LEAD"),
        "Fresh Partner Lead approval failed",
    )
    expect("Q3_AFTER_REAPPROVAL", req_a, state, "SIMULATED")

    print("\nAll Day 63 checks passed.")
    print("No external actions were executed.")


if __name__ == "__main__":
    main()
