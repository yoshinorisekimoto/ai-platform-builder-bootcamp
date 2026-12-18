
"""Day 68 — Beta: scoring calibration and controlled rule changes.
All examples and approval records are synthetic. No operational actions.
"""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from enum import Enum


class Evidence(Enum):
    CLAIM = "UNSUPPORTED_CLAIM"
    ESTIMATE = "SUPPORTED_ESTIMATE"
    FACT = "CONFIRMED_FACT"


@dataclass(frozen=True)
class Rubric:
    version: str
    approved: bool
    effective_date: date
    gp_target: int
    prospect_target: int = 30
    interest_target: int = 10
    reuse_target: int = 100
    growth_target: int = 20
    review_threshold: int = 5
    proposal_threshold: int = 20


@dataclass(frozen=True)
class Project:
    project_id: str
    hours: int
    monthly_gp: int
    potential_partners: int
    interested_partners: int
    reuse_pct: int
    growth_pct: int
    timeline_points: int
    impact_points: int
    evidence: Evidence
    mandatory: bool = False


@dataclass(frozen=True)
class Result:
    action: str
    version: str
    evidence: str
    components: tuple = ()
    preview: bool = False
    allocation_authorized: bool = False

    @property
    def total(self):
        # Score stored in hundredths of a point.
        return sum(v for _, v in self.components) / 100 if self.components else None


def integer(value, lower=0, upper=10**12):
    return type(value) is int and lower <= value <= upper


def reject(audit, reason):
    audit.append(("REJECTED", reason))
    raise ValueError(reason)


def select_rubric(rules, as_of, audit, preview_version=None):
    if (type(rules) is not tuple or not rules
            or type(as_of) is not date):
        reject(audit, "Invalid rubric registry or assessment date")

    if preview_version is None and as_of > date.today():
        reject(audit, "Future formal assessment date")

    if preview_version is not None and (
            type(preview_version) is not str or not preview_version.strip()):
        reject(audit, "Invalid preview version")

    for r in rules:
        if (not isinstance(r, Rubric)
                or type(r.version) is not str or not r.version.strip()
                or r.version != r.version.strip()
                or type(r.approved) is not bool
                or type(r.effective_date) is not date
                or not all(integer(v, 1) for v in (
                    r.gp_target, r.prospect_target, r.interest_target,
                    r.reuse_target, r.growth_target))
                or r.reuse_target > 100
                or not integer(r.review_threshold, 1, 99)
                or not integer(r.proposal_threshold, 2, 100)
                or r.review_threshold >= r.proposal_threshold):
            reject(audit, "Invalid rubric")

    approved = [r for r in rules if r.approved]

    if (len({r.version for r in rules}) != len(rules)
            or len({r.effective_date for r in approved}) != len(approved)):
        reject(audit, "Ambiguous rubric version or effective date")

    if preview_version is not None:
        matches = [r for r in rules if r.version == preview_version]

        if not matches:
            reject(audit, "Unknown preview version")

        return matches[0]

    active = [r for r in approved if r.effective_date <= as_of]

    if not active:
        reject(audit, "No approved effective rubric")

    return max(active, key=lambda r: r.effective_date)


def scaled(value, target, points, divisor=1):
    """Linear scoring, capped at 0..points; round half-up to 0.01."""

    denominator = target * divisor
    numerator = max(0, value) * points * 100
    rounded = (2 * numerator + denominator) // (2 * denominator)

    return min(points * 100, rounded)


def score_project(p, rules, as_of, audit, preview_version=None):
    r = select_rubric(rules, as_of, audit, preview_version)
    preview = preview_version is not None

    if (not isinstance(p, Project)
            or type(p.project_id) is not str or not p.project_id.strip()
            or p.project_id != p.project_id.strip()
            or not integer(p.hours, 1)
            or not integer(p.monthly_gp, -10**12)
            or not integer(p.potential_partners)
            or not integer(p.interested_partners, 0, p.potential_partners)
            or not integer(p.reuse_pct, 0, 100)
            or not integer(p.growth_pct, -100)
            or not integer(p.timeline_points, 0, 20)
            or not integer(p.impact_points, 0, 20)
            or not isinstance(p.evidence, Evidence)
            or type(p.mandatory) is not bool):
        reject(audit, "Invalid project")

    if p.mandatory:
        result = Result(
            "PREVIEW_ESCALATE_MANDATORY"
            if preview else "ESCALATE_MANDATORY",
            r.version, p.evidence.value, preview=preview
        )

    elif p.evidence is Evidence.CLAIM:
        result = Result(
            "PREVIEW_REQUEST_EVIDENCE"
            if preview else "REQUEST_EVIDENCE",
            r.version, p.evidence.value, preview=preview
        )

    else:
        # Market reach and confirmed demand are distinct dimensions.
        # Confirmed interest earns an incremental demand premium.
        # Increasing confirmed interest must never reduce reach points.
        components = (
            ("Resource Efficiency",
             scaled(p.monthly_gp, r.gp_target, 40, p.hours)),

            ("Timeline", p.timeline_points * 100),

            ("Business Impact", p.impact_points * 100),

            ("Market reach",
             scaled(p.potential_partners, r.prospect_target, 4)),

            ("Confirmed interest",
             scaled(p.interested_partners, r.interest_target, 6)),

            ("Reusability",
             scaled(p.reuse_pct, r.reuse_target, 5)),

            ("Market growth",
             scaled(p.growth_pct, r.growth_target, 5)),
        )

        action = (
            "PREVIEW_SCORE"
            if preview else "SCORE_FOR_HUMAN_REVIEW"
        )

        result = Result(
            action, r.version, p.evidence.value, components, preview
        )

    audit.append((
        "PREVIEW" if preview else "SCORED",
        as_of, p, r, result
    ))

    return result


def monitor_change(
    rules, as_of, previous, current, evidence, comparable, audit,
    *, benchmark_id, period_end
):
    """Compare two supplied consecutive, comparable six-month averages."""

    r = select_rubric(rules, as_of, audit)

    if (not integer(previous, 1) or not integer(current)
            or not isinstance(evidence, Evidence)
            or type(comparable) is not bool
            or type(benchmark_id) is not str or not benchmark_id.strip()
            or benchmark_id != benchmark_id.strip()
            or type(period_end) is not date or period_end > as_of):
        reject(audit, "Invalid benchmark observation")

    fingerprint = (
        r.version, benchmark_id, period_end, previous, current
    )

    change = abs(current - previous) * 100

    if evidence is Evidence.CLAIM or not comparable:
        action = "REQUEST_EVIDENCE_OR_COMPARABILITY"

    elif change < previous * r.review_threshold:
        action = "RECORD_ONLY"

    elif change < previous * r.proposal_threshold:
        action = "QUEUE_QUARTERLY_REPORT"

    else:
        action = "PROPOSE_REVIEW"

    original_ref = None

    if action in ("QUEUE_QUARTERLY_REPORT", "PROPOSE_REVIEW"):
        for index, record in enumerate(audit, 1):
            if record[:3] == ("MONITOR", fingerprint, action):
                original_ref = index
                action = "SUPPRESS_DUPLICATE"
                break

    audit.append((
        "MONITOR", fingerprint, action, as_of,
        evidence, comparable, original_ref
    ))

    return action


def check(condition, name):
    if not condition:
        raise RuntimeError("FAIL: " + name)

    print("PASS:", name)


def main():
    audit = []

    today = date.today()
    tomorrow = today + timedelta(days=1)

    v1 = Rubric("v1", True, today - timedelta(days=1), 500)
    v2 = Rubric("v2", False, tomorrow, 800)

    rules = (v1, v2)

    # Q2: identical gross-profit efficiency, different strategic inputs.
    f = Project(
        "F", 20, 8000, 10, 8, 80, 5, 12, 15, Evidence.ESTIMATE
    )

    g = Project(
        "G", 20, 8000, 30, 3, 90, 20, 12, 15, Evidence.ESTIMATE
    )

    rf = score_project(f, rules, today, audit)
    rg = score_project(g, rules, today, audit)

    check(
        rf == score_project(f, rules, today, audit),
        "Repeatable scoring"
    )

    check(
        dict(rf.components)["Resource Efficiency"] == 3200,
        "Resource efficiency: 32/40"
    )

    strategic = lambda result: sum(v for _, v in result.components[3:])

    check(
        strategic(rf) == 1138 and strategic(rg) == 1530,
        "Strategic scoring: F 11.38/20; G 15.30/20"
    )

    check(
        strategic(
            score_project(
                replace(
                    f, potential_partners=40,
                    interested_partners=10, reuse_pct=100,
                    growth_pct=20
                ),
                rules, today, audit
            )
        ) == 2000,
        "Strategic cap: reach plus demand premium"
    )

    # Q3: illustrative remaining scores 44 and 50, as in the case.
    d = Project(
        "D", 10, 4000, 40, 10, 100, 20, 12, 12, Evidence.ESTIMATE
    )

    e = replace(
        d, project_id="E", monthly_gp=3000,
        timeline_points=15, impact_points=15
    )

    rd = score_project(d, rules, today, audit)
    re = score_project(e, rules, today, audit)

    check(
        (rd.version, rd.total, re.total) == ("v1", 76, 74),
        "Approved version: D 76, E 74"
    )

    # F4: test every confirmed-interest count at fixed reach.
    interest_results = [
        score_project(
            replace(d, interested_partners=n),
            rules, today, audit
        )
        for n in range(d.potential_partners + 1)
    ]

    check(
        all(
            a.total <= b.total
            for a, b in zip(interest_results, interest_results[1:])
        ),
        "Confirmed interest is monotonic: 0..40 partners"
    )

    check(
        interest_results[-1].total == 76
        and interest_results[-1].total > re.total,
        "All 40 interested: D remains 76, above E 74"
    )

    # F5: the same value can have different Evidence classifications.
    fact = score_project(
        replace(d, evidence=Evidence.FACT), rules, today, audit
    )

    check(
        fact.components == rd.components
        and fact.evidence == Evidence.FACT.value
        and rd.evidence == Evidence.ESTIMATE.value
        and fact != rd,
        "Evidence grade separate from score"
    )

    pd = score_project(d, rules, today, audit, "v2")
    pe = score_project(e, rules, today, audit, "v2")

    check(
        (pd.action, pd.total, pe.total) == ("PREVIEW_SCORE", 64, 65)
        and pd.preview and pe.preview,
        "Unapproved version: preview only"
    )

    approved = (v1, replace(v2, approved=True))

    check(
        score_project(d, approved, today, audit).version == "v1",
        "Future approval not effective yet"
    )

    effective = (
        v1,
        replace(v2, approved=True, effective_date=today)
    )

    check(
        score_project(d, effective, today, audit).version == "v2"
        and rd.version == "v1" and rd.total == 76,
        "Effective version changes; historical result preserved"
    )

    check(
        score_project(
            replace(d, evidence=Evidence.CLAIM),
            rules, today, audit
        ).action == "REQUEST_EVIDENCE",
        "Unverified inputs blocked"
    )

    check(
        score_project(
            replace(d, mandatory=True), rules, today, audit
        ).action == "ESCALATE_MANDATORY",
        "Mandatory review"
    )

    future_preview = score_project(
        d, approved, tomorrow, audit, "v2"
    )

    check(
        future_preview.action == "PREVIEW_SCORE"
        and future_preview.total == 64,
        "Future-dated preview allowed"
    )

    r = score_project(
        replace(d, mandatory=True), rules, today, audit, "v2"
    )

    check(
        r.action == "PREVIEW_ESCALATE_MANDATORY"
        and r.preview and audit[-1][0] == "PREVIEW",
        "Preview escalation isolated"
    )

    r = score_project(
        replace(d, evidence=Evidence.CLAIM),
        rules, today, audit, "v2"
    )

    check(
        r.action == "PREVIEW_REQUEST_EVIDENCE"
        and r.preview and audit[-1][0] == "PREVIEW",
        "Preview clarification isolated"
    )

    first_period = today - timedelta(days=183)

    def monitor(
        current,
        evidence=Evidence.FACT,
        comparable=True,
        benchmark_id="integration-gp",
        period_end=first_period
    ):
        return monitor_change(
            rules, today, 500, current, evidence, comparable,
            audit, benchmark_id=benchmark_id, period_end=period_end
        )

    for current, expected in (
        (524, "RECORD_ONLY"),
        (525, "QUEUE_QUARTERLY_REPORT"),
        (599, "QUEUE_QUARTERLY_REPORT"),
        (600, "PROPOSE_REVIEW"),
        (800, "PROPOSE_REVIEW"),
        (800, "SUPPRESS_DUPLICATE"),
        (400, "PROPOSE_REVIEW"),
    ):
        check(
            monitor(current) == expected,
            f"Benchmark {current}: {expected}"
        )

    check(
        monitor(800, Evidence.CLAIM)
        == "REQUEST_EVIDENCE_OR_COMPARABILITY",
        "Unsupported change"
    )

    check(
        monitor(800, comparable=False)
        == "REQUEST_EVIDENCE_OR_COMPARABILITY",
        "Non-comparable periods"
    )

    check(
        monitor(800, period_end=today) == "PROPOSE_REVIEW",
        "Same numbers, new period: not suppressed"
    )

    original_index = len(audit)

    check(
        monitor(800, period_end=today) == "SUPPRESS_DUPLICATE"
        and audit[-1][-1] == original_index
        and audit[original_index - 1][2] == "PROPOSE_REVIEW",
        "Exact duplicate links to original audit record"
    )

    check(
        monitor(800, benchmark_id="other-gp", period_end=today)
        == "PROPOSE_REVIEW",
        "Same numbers, different benchmark: not suppressed"
    )

    for invalid in (
        lambda: score_project(
            replace(d, hours=0), rules, today, audit
        ),
        lambda: score_project(
            replace(d, monthly_gp=10**400), rules, today, audit
        ),
        lambda: score_project(
            replace(d, interested_partners=41), rules, today, audit
        ),
        lambda: score_project(d, (v2,), today, audit),
        lambda: score_project(d, (v1, v1), today, audit),
        lambda: monitor_change(
            rules, today, 0, 800, Evidence.FACT, True, audit,
            benchmark_id="integration-gp", period_end=today
        ),
        lambda: score_project(d, approved, tomorrow, audit),
        lambda: monitor_change(
            approved, tomorrow, 500, 800, Evidence.FACT, True,
            audit, benchmark_id="integration-gp", period_end=today
        ),
        lambda: monitor(800, benchmark_id=""),
        lambda: monitor(800, period_end=tomorrow),
    ):
        before = len(audit)

        try:
            invalid()

        except ValueError:
            check(
                len(audit) == before + 1
                and audit[-1][0] == "REJECTED",
                "Invalid input audited"
            )

        else:
            raise RuntimeError("FAIL: invalid input accepted")

    check(
        all(
            record[-1].evidence == record[2].evidence.value
            for record in audit
            if record[0] in ("SCORED", "PREVIEW")
        ),
        "Evidence grade retained in every assessment outcome"
    )

    check(
        all(
            not record[-1].allocation_authorized
            for record in audit
            if record[0] in ("SCORED", "PREVIEW")
        ),
        "Human authority"
    )

    print("Audit records:", len(audit))
    print("No resource allocation, rule activation or external actions executed.")


if __name__ == "__main__":
    main()
