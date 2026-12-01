
"""Day 64 — Repeatable Prioritization & Alternative Planning.

Run: python3 week13/day64.py
Synthetic data only. Evidence references and confirmer names are NOT authenticated.
No API execution, resource booking, or Partner commitment.
"""
from dataclasses import dataclass
from itertools import combinations
from math import isclose

RULEBOOK_VERSION = "day64-draft-v2"
WEIGHTS = {
    "business_impact": 35,
    "strategic_importance": 30,
    "partner_impact": 20,
    "engineering_efficiency": 15,
}
LEVELS = {"LOW": 0.0, "MEDIUM": 0.5, "HIGH": 1.0}
CAPACITY_HOURS = 20
MAX_OPTIONAL_ITEMS = 15


@dataclass(frozen=True)
class WorkItem:
    agency: str
    case_id: str
    name: str
    hours: int
    criticality: str
    evidence_verified: bool
    evidence_ref: str
    confirmed_by: str
    ratings: dict
    rationale: str


@dataclass(frozen=True)
class Plan:
    items: tuple
    hours: int
    optional_points: float
    rulebook_version: str
    weights: tuple


@dataclass(frozen=True)
class PlanningResult:
    status: str
    plans: tuple
    clarification: tuple
    critical_items: tuple
    critical_hours: int
    shortfall_hours: int
    rulebook_version: str
    weights: tuple


def validate_weights(weights):
    if set(weights) != set(WEIGHTS):
        raise ValueError("Invalid rulebook categories")

    if any(
        type(v) not in (int, float) or not 0 <= v <= 100
        for v in weights.values()
    ):
        raise ValueError("Weights must be valid numbers, not booleans")

    if not isclose(
        sum(weights.values()), 100, rel_tol=0, abs_tol=1e-8
    ):
        raise ValueError("Rulebook weights must total 100")


def key(item):
    return (item.agency, item.case_id)


def evidence_is_valid(item):
    """Synthetic validity check, NOT real evidence verification."""
    return (
        type(item.evidence_verified) is bool
        and item.evidence_verified is True
        and isinstance(item.evidence_ref, str)
        and bool(item.evidence_ref.strip())
    )


def score(item, weights=WEIGHTS):
    """Score optional work, or return None for missing evidence."""
    validate_weights(weights)

    if not evidence_is_valid(item):
        return None

    if set(item.ratings) != set(weights):
        return None

    if any(
        level not in LEVELS for level in item.ratings.values()
    ):
        return None

    return round(
        sum(
            weights[k] * LEVELS[item.ratings[k]]
            for k in weights
        ),
        2,
    )


def plan_options(
    items,
    capacity=CAPACITY_HOURS,
    weights=WEIGHTS,
    version=RULEBOOK_VERSION,
):
    """Generate synthetic plans for Human review only."""
    validate_weights(weights)

    if type(capacity) is not int or capacity < 0:
        raise ValueError("Capacity must be a nonnegative integer")

    if not isinstance(version, str) or not version.strip():
        raise ValueError("A rulebook version is required")

    if len({key(i) for i in items}) != len(items):
        raise ValueError("Duplicate Agency and case ID")

    if any(
        type(i.hours) is not int or i.hours <= 0
        for i in items
    ):
        raise ValueError("Hours must be positive integers")

    if any(
        i.criticality not in ("CRITICAL", "NORMAL")
        for i in items
    ):
        raise ValueError("Unknown criticality")

    audit_weights = tuple(sorted(weights.items()))
    critical = []
    normal = []
    clarification = []

    for item in items:
        if item.criticality == "CRITICAL":
            if (
                not evidence_is_valid(item)
                or item.confirmed_by != "PLATFORM_ENGINEERING"
            ):
                clarification.append(
                    (key(item), "Criticality confirmation missing")
                )
            else:
                critical.append(item)
        else:
            if score(item, weights) is None:
                clarification.append(
                    (key(item), "Missing or invalid scoring evidence")
                )
            else:
                normal.append(item)

    critical_hours = sum(i.hours for i in critical)
    critical_ids = tuple(key(i) for i in critical)

    missing_critical = any(
        reason == "Criticality confirmation missing"
        for _, reason in clarification
    )

    if (
        missing_critical
        or critical_hours > capacity
        or len(normal) > MAX_OPTIONAL_ITEMS
    ):
        return PlanningResult(
            "ESCALATE",
            (),
            tuple(clarification),
            critical_ids,
            critical_hours,
            max(0, critical_hours - capacity),
            version,
            audit_weights,
        )

    options = []

    for n in range(len(normal) + 1):
        for subset in combinations(normal, n):
            total = critical_hours + sum(
                item.hours for item in subset
            )

            if total <= capacity:
                options.append(
                    Plan(
                        critical_ids
                        + tuple(key(item) for item in subset),
                        total,
                        round(
                            sum(
                                score(item, weights)
                                for item in subset
                            ),
                            2,
                        ),
                        version,
                        audit_weights,
                    )
                )

    options.sort(
        key=lambda p: (-p.optional_points, p.hours, p.items)
    )

    return PlanningResult(
        "HUMAN_REVIEW",
        tuple(options),
        tuple(clarification),
        critical_ids,
        critical_hours,
        0,
        version,
        audit_weights,
    )


def check(condition, message):
    if not condition:
        raise RuntimeError("TEST FAILED: " + message)


def make_item(
    agency,
    case_id,
    name,
    hours,
    criticality="NORMAL",
    verified=True,
    evidence_ref="SYNTHETIC-EVIDENCE",
    confirmed_by="PLATFORM_ENGINEERING",
    ratings=None,
    rationale="Synthetic evaluation",
):
    return WorkItem(
        agency,
        case_id,
        name,
        hours,
        criticality,
        verified,
        evidence_ref,
        confirmed_by,
        ratings if ratings is not None else {},
        rationale,
    )


def main():
    c = make_item(
        "Agency_C", "C1", "C_CRITICAL_FIX", 10, "CRITICAL"
    )

    a = make_item(
        "Agency_A",
        "A1",
        "A_LIMITED_PILOT",
        6,
        ratings={
            "business_impact": "MEDIUM",
            "strategic_importance": "HIGH",
            "partner_impact": "MEDIUM",
            "engineering_efficiency": "HIGH",
        },
    )

    b = make_item(
        "Agency_B",
        "B1",
        "B_FEATURE_EXPANSION",
        8,
        ratings={
            "business_impact": "HIGH",
            "strategic_importance": "LOW",
            "partner_impact": "HIGH",
            "engineering_efficiency": "MEDIUM",
        },
    )

    items = [c, a, b]
    result = plan_options(items)

    check(
        result.status == "HUMAN_REVIEW"
        and not result.clarification,
        "Base planning",
    )

    check(
        all(
            ("Agency_C", "C1") in p.items
            and p.hours <= CAPACITY_HOURS
            for p in result.plans
        ),
        "Criticality and capacity",
    )

    check(
        not any(
            {("Agency_A", "A1"), ("Agency_B", "B1")}
            <= set(p.items)
            for p in result.plans
        ),
        "Infeasible combination",
    )

    check(
        result.plans[0].items[-1] == ("Agency_A", "A1"),
        "Baseline ranking",
    )

    check(
        all(
            p.rulebook_version == RULEBOOK_VERSION
            and p.weights == tuple(sorted(WEIGHTS.items()))
            for p in result.plans
        ),
        "Rulebook provenance",
    )

    print(
        "RULEBOOK:", RULEBOOK_VERSION,
        "(DRAFT; Human review required)"
    )
    print("CAPACITY:", CAPACITY_HOURS, "hours")

    for item in (a, b):
        points = score(item)
        print(
            f"{item.agency}/{item.case_id}",
            item.name,
            "| optional-item points:", points,
            "| hours:", item.hours,
            "| points/hour:", round(points / item.hours, 2),
        )

    print(
        "\nFeasible alternatives "
        "(optional-work subtotal only; NOT approved):"
    )

    for plan in result.plans:
        identifiers = "+".join(
            f"{agency}/{case_id}"
            for agency, case_id in plan.items
        )
        print(
            identifiers,
            "| hours:", plan.hours,
            "| optional-work subtotal:", plan.optional_points,
            "| rulebook:", plan.rulebook_version,
        )

    revised = dict(
        WEIGHTS,
        business_impact=50,
        strategic_importance=15,
    )
    alternative = plan_options(
        items,
        weights=revised,
        version="day64-scenario-v2",
    )

    check(
        alternative.plans[0].items[-1] == ("Agency_B", "B1"),
        "Reweighted ranking",
    )
    print("RULEBOOK_CHANGE_SCENARIO: PASS")

    d = make_item(
        "Agency_D", "D1", "D_UNVERIFIED", 2,
        verified=False, ratings=a.ratings,
    )
    missing = plan_options(items + [d])

    check(
        missing.clarification == (
            (
                ("Agency_D", "D1"),
                "Missing or invalid scoring evidence",
            ),
        ),
        "Missing evidence",
    )
    print("MISSING_EVIDENCE: PASS")

    bad_critical = make_item(
        "Agency_E", "E1", "E_CRITICAL", 2,
        "CRITICAL", verified=False,
    )
    bad = plan_options(items + [bad_critical])

    check(
        bad.status == "ESCALATE"
        and not bad.plans
        and bool(bad.clarification),
        "Unverified critical",
    )
    print("UNVERIFIED_CRITICAL: PASS")

    overloaded = plan_options([
        c,
        make_item(
            "Agency_F", "F1", "F_CRITICAL", 12, "CRITICAL"
        ),
        d,
    ])

    check(
        overloaded.status == "ESCALATE"
        and overloaded.shortfall_hours == 2
        and len(overloaded.critical_items) == 2
        and bool(overloaded.clarification),
        "Critical capacity shortfall",
    )
    print("CRITICAL_SHORTFALL_WITH_CLARIFICATION: PASS")

    # Fugu fix: the string "false" must never count as True.
    false_normal = make_item(
        "Agency_G", "G1", "G_FALSE_NORMAL", 2,
        verified="false", ratings=a.ratings,
    )
    false_critical = make_item(
        "Agency_H", "H1", "H_FALSE_CRITICAL", 2,
        "CRITICAL", verified="false",
    )

    check(
        score(false_normal) is None,
        "String false incorrectly passed scoring",
    )

    false_result = plan_options(items + [false_critical])
    check(
        false_result.status == "ESCALATE"
        and not false_result.plans,
        "String false incorrectly passed criticality",
    )
    print("STRICT_BOOLEAN_EVIDENCE: PASS")

    validate_weights({
        "business_impact": 33.3,
        "strategic_importance": 33.3,
        "partner_impact": 33.4,
        "engineering_efficiency": 0,
    })

    for label, callback in [
        (
            "NEGATIVE_CAPACITY",
            lambda: plan_options(items, capacity=-1),
        ),
        (
            "BOOL_HOURS",
            lambda: plan_options([
                make_item("X", "1", "x", True)
            ]),
        ),
        (
            "FLOAT_HOURS",
            lambda: plan_options([
                make_item("X", "1", "x", 1.5)
            ]),
        ),
        (
            "BOOL_WEIGHT",
            lambda: validate_weights(
                dict(WEIGHTS, business_impact=True)
            ),
        ),
    ]:
        try:
            callback()
        except ValueError:
            print(label + ": PASS")
        else:
            raise RuntimeError("TEST FAILED: " + label)

    print("DECIMAL_WEIGHTS: PASS")
    print("PLAN_PROVENANCE_AND_CAPACITY: PASS")
    print("No external actions were executed.")

    print(
        "\nAll Day 64 tests passed. "
        "Human retains final allocation and commitments."
    )


if __name__ == "__main__":
    main()
