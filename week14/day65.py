
"""Day65: synthetic management feedback loop; no external actions."""

from dataclasses import dataclass, replace
from enum import Enum
from typing import Optional

class Action(Enum):
    CLARIFY_REASON = 'CLARIFY_REASON'
    SEEK_ALTERNATIVE = 'SEEK_ALTERNATIVE'
    COLLECT_EVIDENCE = 'COLLECT_EVIDENCE'
    REPORT_TO_LEAD = 'REPORT_TO_LEAD'
    PREPARE_BUSINESS_CASE = 'PREPARE_BUSINESS_CASE'
    PAUSE_CASE = 'PAUSE_CASE'


@dataclass(frozen=True)
class Case:
    partner: str
    case_id: str
    tier: str
    timeline: str
    evidence_missing: tuple
    evidence_validated: bool = False
    disclosure: str = 'AVAILABLE'
    deadline_near: bool = False
    no_progress: bool = False
    attempts: int = 0
    paused: bool = False


@dataclass(frozen=True)
class Guidance:
    partner: str
    case_id: str
    instruction: str
    rationale: str


@dataclass(frozen=True)
class Audit:
    actor: str
    partner: str
    case_id: str
    event: str
    before: Case
    after: Case
    outcome: str
    guidance: Optional[Guidance] = None


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(case):
    if not isinstance(case, Case):
        raise ValueError('Invalid case type')
    if not all(map(nonempty, (
        case.partner, case.case_id,
        case.tier, case.timeline
    ))):
        raise ValueError('Invalid case context')

    if (
        type(case.evidence_missing) is not tuple
        or not all(map(nonempty, case.evidence_missing))
    ):
        raise ValueError('Invalid missing Evidence')

    if any(type(v) is not bool for v in (
        case.evidence_validated,
        case.deadline_near,
        case.no_progress,
        case.paused
    )):
        raise ValueError('Invalid Boolean state')

    if case.evidence_validated and case.evidence_missing:
        raise ValueError('Contradictory Evidence state')

    if type(case.attempts) is not int or case.attempts < 0:
        raise ValueError('Invalid attempts')

    if not isinstance(case.disclosure, str):
        raise ValueError('Invalid disclosure')


def select_action(case, retry_limit):
    if (
        case.deadline_near
        or case.no_progress
        or case.attempts >= retry_limit
    ):
        return Action.REPORT_TO_LEAD

    if case.paused:
        return Action.PAUSE_CASE

    if not case.evidence_missing:
        if (
            case.evidence_validated
            and case.disclosure == 'AVAILABLE'
        ):
            return Action.PREPARE_BUSINESS_CASE

        return Action.REPORT_TO_LEAD

    return {
        'UNKNOWN': Action.CLARIFY_REASON,
        'RESTRICTED': Action.SEEK_ALTERNATIVE,
        'AVAILABLE': Action.COLLECT_EVIDENCE,
    }.get(case.disclosure, Action.REPORT_TO_LEAD)


def next_action(case, retry_limit, audit):
    try:
        validate(case)

        if type(retry_limit) is not int or retry_limit < 1:
            raise ValueError('Invalid retry limit')

        action = select_action(case, retry_limit)

    except ValueError as exc:
        audit.append(Audit(
            'PLATFORM_AGENT',
            getattr(case, 'partner', None),
            getattr(case, 'case_id', None),
            'ACTION_REJECTED',
            case,
            case,
            str(exc)
        ))
        raise

    audit.append(Audit(
        'PLATFORM_AGENT',
        case.partner,
        case.case_id,
        'ACTION_SELECTED',
        case,
        case,
        action.value
    ))

    return action


def apply_guidance(case, guidance, audit):
    try:
        validate(case)

        if not isinstance(guidance, Guidance):
            raise ValueError('Invalid guidance type')

        if (guidance.partner, guidance.case_id) != (
            case.partner, case.case_id
        ):
            raise ValueError('Guidance scope mismatch')

        if not nonempty(guidance.rationale):
            raise ValueError('Invalid rationale')

        if guidance.instruction not in ('PAUSE', 'CONTINUE'):
            raise ValueError('Unknown guidance')

        updated = replace(
            case,
            paused=guidance.instruction == 'PAUSE'
        )

    except ValueError as exc:
        audit.append(Audit(
            'SYNTHETIC_LEAD',
            getattr(case, 'partner', None),
            getattr(case, 'case_id', None),
            'GUIDANCE_REJECTED',
            case,
            case,
            str(exc),
            guidance
        ))
        raise

    audit.append(Audit(
        'SYNTHETIC_LEAD',
        case.partner,
        case.case_id,
        'GUIDANCE_ACCEPTED',
        case,
        updated,
        'ACCEPTED',
        guidance
    ))

    return updated


def check(condition, name):
    if not condition:
        raise RuntimeError('FAIL: ' + name)

    print('PASS:', name)


def main():
    audit = []
    limit = 3  # Synthetic configuration only.

    b = Case(
        'B',
        'B1',
        'EXISTING',
        'Renewal in 3 months',
        ('Economic Buyer', 'Decision Criteria'),
        disclosure='UNKNOWN'
    )

    a = Case(
        'A',
        'A1',
        'STRATEGIC',
        'Pilot in 2 weeks',
        (),
        evidence_validated=True
    )

    scenarios = [
        (b, Action.CLARIFY_REASON),
        (
            replace(b, disclosure='RESTRICTED'),
            Action.SEEK_ALTERNATIVE
        ),
        (
            replace(b, disclosure='AVAILABLE'),
            Action.COLLECT_EVIDENCE
        ),
        (a, Action.PREPARE_BUSINESS_CASE),
        (
            replace(a, disclosure='RESTRICTED'),
            Action.REPORT_TO_LEAD
        ),
        (
            replace(a, disclosure='UNKNOWN'),
            Action.REPORT_TO_LEAD
        ),
        (
            replace(a, evidence_validated=False),
            Action.REPORT_TO_LEAD
        ),
        (
            replace(a, deadline_near=True),
            Action.REPORT_TO_LEAD
        ),
        (
            replace(a, no_progress=True),
            Action.REPORT_TO_LEAD
        ),
        (
            replace(a, attempts=3),
            Action.REPORT_TO_LEAD
        ),
        (
            replace(b, disclosure='UNRECOGNIZED'),
            Action.REPORT_TO_LEAD
        ),
    ]

    for i, (case, expected) in enumerate(scenarios, 1):
        check(
            next_action(case, limit, audit) == expected,
            f'Action scenario {i}: {expected.value}'
        )

    pause = Guidance(
        'B', 'B1', 'PAUSE', 'Evidence incomplete'
    )

    resume = Guidance(
        'B', 'B1', 'CONTINUE', 'Seek new Evidence'
    )

    paused = apply_guidance(b, pause, audit)

    check(
        next_action(paused, limit, audit) == Action.PAUSE_CASE,
        'Lead pause'
    )

    check(
        apply_guidance(paused, resume, audit) == b,
        'Lead continue preserves case context'
    )

    blocked = replace(paused, attempts=3)
    resumed = apply_guidance(blocked, resume, audit)

    check(
        next_action(resumed, limit, audit)
        == Action.REPORT_TO_LEAD,
        'Continue cannot override retry boundary'
    )

    for label, case, guidance in [
        (
            'Different partner',
            replace(b, partner='D'),
            pause
        ),
        (
            'Same partner, different case',
            replace(b, case_id='B2'),
            pause
        ),
        (
            'Empty rationale',
            b,
            replace(pause, rationale=' ')
        ),
        (
            'Non-string rationale',
            b,
            replace(pause, rationale=None)
        ),
    ]:
        try:
            apply_guidance(case, guidance, audit)

        except ValueError:
            check(
                audit[-1].event == 'GUIDANCE_REJECTED',
                label
            )

        else:
            raise RuntimeError('FAIL: ' + label)

    for label, invalid in [
        (
            'None Evidence',
            replace(a, evidence_missing=None)
        ),
        (
            'String Evidence',
            replace(a, evidence_missing='')
        ),
        (
            'Negative attempts',
            replace(b, attempts=-1)
        ),
        (
            'Boolean attempts',
            replace(b, attempts=True)
        ),
        (
            'String validation',
            replace(a, evidence_validated='true')
        ),
    ]:
        try:
            next_action(invalid, limit, audit)

        except ValueError:
            check(
                audit[-1].event == 'ACTION_REJECTED',
                label
            )

        else:
            raise RuntimeError('FAIL: ' + label)

    accepted = [
        r for r in audit
        if r.event == 'GUIDANCE_ACCEPTED'
    ]

    rejected = [
        r for r in audit
        if r.event == 'GUIDANCE_REJECTED'
    ]

    check(
        len(audit) == 25
        and len(accepted) == 3
        and len(rejected) == 4
        and all(r.actor and r.case_id for r in audit)
        and accepted[0].before == b
        and accepted[0].after == paused
        and accepted[0].guidance == pause
        and all(r.before == r.after for r in rejected),
        'Audit completeness for tested operations'
    )

    print('Audit records:', len(audit))
    print('No external actions or policy changes executed.')


if __name__ == '__main__':
    main()
