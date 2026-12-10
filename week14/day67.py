
"""Day 67: synthetic decision-ready recommendations; no execution."""

from dataclasses import dataclass, replace
from enum import Enum
from math import isfinite
from typing import Optional


class Evidence(Enum):
    CLAIM = 'UNSUPPORTED_CLAIM'
    ESTIMATE = 'SUPPORTED_ESTIMATE'
    FACT = 'CONFIRMED_FACT'


@dataclass(frozen=True)
class Project:
    name: str
    hours: float
    monthly_gp: float
    points: tuple  # Approved rubric outputs: 40, 20, 20, 20
    evidence: Evidence
    schedule_feasible: Optional[bool] = None
    mandatory: bool = False

    @property
    def score(self):
        return sum(self.points)

    @property
    def efficiency(self):
        return self.monthly_gp / self.hours


@dataclass(frozen=True)
class Portfolio:
    total_hours: float
    committed_hours: float
    projects: tuple
    decision_due: bool


@dataclass(frozen=True)
class Result:
    action: str
    recommendation: Optional[str]
    reason: str
    rows: tuple
    evidence_requests: tuple
    schedule_requests: tuple
    human_review: bool = True
    allocation_authorized: bool = False


def number(value):
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def valid(p):
    if (not isinstance(p, Portfolio)
            or not number(p.total_hours)
            or not number(p.committed_hours)
            or not 0 <= p.committed_hours <= p.total_hours
            or type(p.decision_due) is not bool
            or type(p.projects) is not tuple or not p.projects):
        return False

    for x in p.projects:
        if (not isinstance(x, Project)
                or not isinstance(x.name, str) or not x.name.strip()
                or not number(x.hours) or x.hours <= 0
                or not number(x.monthly_gp)
                or not isfinite(x.efficiency)
                or type(x.points) is not tuple or len(x.points) != 4
                or not all(number(v) and 0 <= v <= cap
                           for v, cap in zip(x.points, (40, 20, 20, 20)))
                or not isinstance(x.evidence, Evidence)
                or (x.schedule_feasible is not None
                    and type(x.schedule_feasible) is not bool)
                or type(x.mandatory) is not bool):
            return False

    return len({x.name for x in p.projects}) == len(p.projects)


def recommend(p, audit):
    if not valid(p):
        audit.append(('REJECTED', p, 'Invalid portfolio'))
        raise ValueError('Invalid portfolio')

    free = p.total_hours - p.committed_hours

    rows = tuple((x.name, x.hours, x.monthly_gp, x.efficiency,
                  x.score, x.evidence.value, x.schedule_feasible,
                  x.mandatory) for x in p.projects)

    requests = tuple(x.name for x in p.projects
                     if x.evidence is Evidence.CLAIM)

    schedule_requests = tuple(x.name for x in p.projects
                              if x.hours <= free
                              and x.schedule_feasible is None)

    def finish(action, name, reason):
        result = Result(action, name, reason, rows, requests,
                        schedule_requests)
        audit.append(('EVALUATED', p, result))
        return result

    if any(x.mandatory for x in p.projects):
        return finish('ESCALATE_MANDATORY', None,
                      'Separate mandatory review; no allocation change')

    eligible = [x for x in p.projects if x.hours <= free
                and x.schedule_feasible is True
                and x.evidence is not Evidence.CLAIM]

    pending = [x for x in p.projects if x.hours <= free
               and x.schedule_feasible is not False
               and (x.evidence is Evidence.CLAIM
                    or x.schedule_feasible is None)]

    if pending and not p.decision_due:
        return finish('CLARIFY_BEFORE_DECISION', None,
                      'Verify material evidence and schedule')

    if not eligible:
        return finish('NO_SUPPORTED_RECOMMENDATION', None,
                      'No evidence-supported feasible option')

    best = max(x.score for x in eligible)
    leaders = [x for x in eligible if x.score == best]

    if len(leaders) != 1:
        return finish('REVIEW_TIE', None, 'Equal eligible scores')

    return finish('RECOMMEND_FOR_REVIEW', leaders[0].name,
                  'Highest supported score within uncommitted capacity')


def check(condition, name):
    if not condition:
        raise RuntimeError('FAIL: ' + name)

    print('PASS:', name)


def main():
    audit = []

    d = Project('D', 10, 4000, (36, 12, 16, 18), Evidence.CLAIM, True)
    e = Project('E', 10, 3000, (27, 18, 15, 14), Evidence.ESTIMATE, True)

    base = Portfolio(40, 30, (d, e), True)
    verified = replace(d, evidence=Evidence.ESTIMATE)

    cases = [
        (base, 'RECOMMEND_FOR_REVIEW', 'E'),

        (replace(base, decision_due=False),
         'CLARIFY_BEFORE_DECISION', None),

        (replace(base, projects=(verified, e)),
         'RECOMMEND_FOR_REVIEW', 'D'),

        (replace(base, projects=(d,)),
         'NO_SUPPORTED_RECOMMENDATION', None),

        (replace(base, projects=(d, replace(e, mandatory=True))),
         'ESCALATE_MANDATORY', None),

        (replace(base, committed_hours=35),
         'NO_SUPPORTED_RECOMMENDATION', None),

        (replace(base, projects=(verified, replace(e, points=(35, 18, 15, 14)))),
         'REVIEW_TIE', None),

        (replace(base, projects=(replace(verified, schedule_feasible=None), e)),
         'RECOMMEND_FOR_REVIEW', 'E'),

        (replace(base, projects=(replace(verified, hours=40), e)),
         'RECOMMEND_FOR_REVIEW', 'E'),
    ]

    for i, (p, action, name) in enumerate(cases, 1):
        r = recommend(p, audit)

        check((r.action, r.recommendation) == (action, name),
              f'{i}: {action}')

    for invalid in (
        replace(base, committed_hours=41),
        replace(base, projects=(replace(d, points=(41, 12, 16, 18)),)),
        replace(base, projects=(d, d)),
        replace(base, projects=(replace(d, monthly_gp=10**400), e))
    ):
        before = len(audit)

        try:
            recommend(invalid, audit)

        except ValueError:
            check(len(audit) == before + 1 and audit[-1][0] == 'REJECTED',
                  'Invalid input audited')

        else:
            raise RuntimeError('FAIL: invalid input accepted')

    check(d.score == 82 and e.score == 74 and d.efficiency == 400
          and e.efficiency == 300, 'Score and gross profit efficiency')

    check(audit[0][2].evidence_requests == ('D',),
          'Evidence request retained')

    # F2: Schedule-only clarification and deadline handling.
    unscheduled = replace(verified, schedule_feasible=None)

    p = replace(base, projects=(unscheduled, e), decision_due=False)

    r = recommend(p, audit)

    check(r.action == 'CLARIFY_BEFORE_DECISION'
          and r.evidence_requests == ()
          and r.schedule_requests == ('D',),
          'Schedule-only clarification named')

    r = recommend(replace(p, decision_due=True), audit)

    check(r.recommendation == 'E' and r.schedule_requests == ('D',),
          'Schedule request retained at deadline')

    check(all(r.human_review and not r.allocation_authorized
              for event, _, r in audit if event == 'EVALUATED'),
          'Human authority')

    print('Audit records:', len(audit))
    print('No external actions or resource allocation executed.')


if __name__ == '__main__':
    main()
