
"""Day 66: synthetic decision revalidation; no plan changes executed."""

from dataclasses import dataclass, replace
from enum import Enum


class Evidence(Enum):
    CLAIM = 'UNSUPPORTED_CLAIM'
    ESTIMATE = 'SUPPORTED_ESTIMATE'
    FACT = 'CONFIRMED_FACT'


class Impact(Enum):
    UNKNOWN = 'UNKNOWN'
    NON_MATERIAL = 'NON_MATERIAL'
    MATERIAL = 'MATERIAL'


class Comparison(Enum):
    PENDING = 'PENDING'
    INSUFFICIENT = 'INSUFFICIENT_JUSTIFICATION'
    JUSTIFIED = 'CHANGE_JUSTIFIED'


class Alternative(Enum):
    PENDING = 'PENDING'
    AGREED_FEASIBLE = 'AGREED_FEASIBLE'
    UNAVAILABLE = 'UNAVAILABLE'


@dataclass(frozen=True)
class Case:
    decision_id: str
    evidence: Evidence
    impact: Impact
    comparison: Comparison = Comparison.PENDING
    alternative: Alternative = Alternative.PENDING
    urgent: bool = False


@dataclass(frozen=True)
class Result:
    action: str
    escalate: bool
    change_authorized: bool = False


def revalidate(case, audit):
    if (
        not isinstance(case, Case)
        or not isinstance(case.decision_id, str)
        or not case.decision_id.strip()
        or not isinstance(case.evidence, Evidence)
        or not isinstance(case.impact, Impact)
        or not isinstance(case.comparison, Comparison)
        or not isinstance(case.alternative, Alternative)
        or type(case.urgent) is not bool
    ):
        audit.append(('REJECTED', case, 'Invalid input'))
        raise ValueError('Invalid case input')

    escalate = case.urgent

    if case.evidence is Evidence.CLAIM:
        action = 'REQUEST_EVIDENCE'

    elif case.impact is Impact.UNKNOWN:
        action = 'ASSESS_MATERIALITY'

    elif case.impact is Impact.NON_MATERIAL:
        action = 'EXPLORE_WITHOUT_CHANGING_PLAN'

    else:
        escalate = True

        if case.comparison is Comparison.PENDING:
            action = 'COMPARE_PARTNER_IMPACTS'

        elif case.alternative is Alternative.PENDING:
            action = 'EXPLORE_AND_CONSULT'

        elif case.alternative is Alternative.AGREED_FEASIBLE:
            action = 'RECOMMEND_AGREED_REVISION'

        elif case.comparison is Comparison.JUSTIFIED:
            action = 'RECOMMEND_CHANGE_FOR_REVIEW'

        else:
            action = 'RECOMMEND_KEEP_PLAN'

    result = Result(action, escalate)
    audit.append(('EVALUATED', case, result))

    return result


def check(condition, name):
    if not condition:
        raise RuntimeError('FAIL: ' + name)
    print('PASS:', name)


def main():
    audit = []

    base = Case(
        'A-PILOT-01',
        Evidence.FACT,
        Impact.MATERIAL
    )

    assessed = replace(
        base, comparison=Comparison.INSUFFICIENT
    )

    agreed = replace(
        assessed, alternative=Alternative.AGREED_FEASIBLE
    )

    refused = replace(
        assessed, alternative=Alternative.UNAVAILABLE
    )

    scenarios = [
        (replace(agreed, evidence=Evidence.CLAIM),
         'REQUEST_EVIDENCE', False),

        (replace(agreed, evidence=Evidence.CLAIM, urgent=True),
         'REQUEST_EVIDENCE', True),

        (replace(base, impact=Impact.UNKNOWN),
         'ASSESS_MATERIALITY', False),

        (replace(agreed, impact=Impact.NON_MATERIAL),
         'EXPLORE_WITHOUT_CHANGING_PLAN', False),

        (base, 'COMPARE_PARTNER_IMPACTS', True),

        (replace(base, alternative=Alternative.AGREED_FEASIBLE),
         'COMPARE_PARTNER_IMPACTS', True),

        (assessed, 'EXPLORE_AND_CONSULT', True),

        (agreed, 'RECOMMEND_AGREED_REVISION', True),

        (refused, 'RECOMMEND_KEEP_PLAN', True),

        (replace(refused, comparison=Comparison.JUSTIFIED),
         'RECOMMEND_CHANGE_FOR_REVIEW', True),

        (replace(agreed, evidence=Evidence.ESTIMATE),
         'RECOMMEND_AGREED_REVISION', True),
    ]

    for i, (case, action, escalate) in enumerate(scenarios, 1):
        check(
            revalidate(case, audit) == Result(action, escalate),
            f'{i}: {action}'
        )

    for invalid in (
        None,
        replace(base, urgent='true'),
        replace(base, comparison='JUSTIFIED'),
        replace(base, decision_id='')
    ):
        try:
            revalidate(invalid, audit)

        except ValueError:
            check(
                audit[-1][0] == 'REJECTED',
                'Invalid input audited'
            )

        else:
            raise RuntimeError('FAIL: invalid input accepted')

    check(
        len(audit) == 15
        and all(
            not result.change_authorized
            for event, _, result in audit
            if event == 'EVALUATED'
        ),
        'Audit and Human authority'
    )

    print('Audit records:', len(audit))
    print('No plan changes or external actions executed.')


if __name__ == '__main__':
    main()
