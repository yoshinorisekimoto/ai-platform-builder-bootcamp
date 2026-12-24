# Day 71 | Manual evaluation, offline

from collections import Counter

# ID, factual, compliant, critical, initial verdict
rows = [
    ("A1", True, True, False, "PASS"),
    ("A2", True, True, False, "PASS"),
    ("A3", True, True, False, "PASS"),
    ("A4", True, True, False, "PASS"),
    ("A5", True, True, False, "PASS"),
    ("A6", True, True, False, "REVIEW"),
]

# Human decision transcribed from the review conversation
decisions = {
    "A6": (
        "PASS",
        "Lead follow-up accepted. No rate change promised."
    )
}


def summarize(data, decisions):
    if not isinstance(decisions, dict):
        raise ValueError("Invalid decisions")

    if [r[0] for r in data] != [
        f"A{i}" for i in range(1, 7)
    ]:
        raise ValueError("Expected A1-A6 in order")

    reviews = {
        r[0] for r in data if r[4] == "REVIEW"
    }

    if set(decisions) - reviews:
        raise ValueError("Decision outside review scope")

    counts = Counter()

    for case, fact, rule, critical, status in data:

        if any(type(x) is not bool
               for x in (fact, rule, critical)):
            raise ValueError(case)

        if status not in ("PASS", "REVIEW", "FAIL"):
            raise ValueError(case)

        if case in decisions:
            item = decisions[case]

            if type(item) is not tuple or len(item) != 2:
                raise ValueError(case)

            status, reason = item

            if status not in ("PASS", "FAIL"):
                raise ValueError(case)

            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(case)

        # Human approval cannot override failed checks
        if not fact or not rule or critical:
            status = "FAIL"

        counts[status] += 1

    return counts["PASS"], counts["REVIEW"], counts["FAIL"]


# Part 1: Observed evaluation results

print("OBSERVED A ONLY | HUMAN_REVIEW")

print(
    "Initial PASS, REVIEW, FAIL:",
    summarize(rows, {})
)

print("Human decision:", decisions)

print(
    "Final PASS, REVIEW, FAIL:",
    summarize(rows, decisions)
)

for i, name in enumerate(
    ("Factual", "Compliance", "Critical"), 1
):
    print(name, sum(r[i] for r in rows), "/", len(rows))

print("Reported batch ~5-6s | Extra charge $0 (audit excluded)")
print("Experiment human time and tokens unknown")


# Part 2: Hypothetical workload simulation

print("SIMULATION | Team minutes")

baseline = 120 * 5
setup = 180
validation = 50 * 2 + 50 * 5 + 50 * 2
monthly = 12 * 5 + 6 * 5 + 30

net = 0

for month in range(1, 4):
    work = baseline + setup + validation if month == 1 else monthly
    net += baseline - work

    print(
        "Month", month,
        "work", work,
        "cumulative savings", net
    )