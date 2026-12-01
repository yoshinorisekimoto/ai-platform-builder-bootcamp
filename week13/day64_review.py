
"""Day 64 — Final Independent Fugu Review.

Run: python3 week13/day64_review.py
Review only. No external configuration actions.
"""

import os
from pathlib import Path
from openai import OpenAI


SOURCE = Path(__file__).with_name("day64.py")

INSTRUCTIONS = """
You are an independent Python and AI Governance reviewer.

Review the REVISED Day 64 Python prototype.

The previous review identified:
1. Unverified criticality and missing evidence.
2. Weak input validation and misleading scores.
3. Missing rulebook provenance and planning constraints.

The revised code attempts to address these findings.

Your task:
- Verify whether those corrections actually work.
- Identify remaining concrete bugs or governance failures.
- Distinguish prototype limitations from defects.
- Do not repeat previously fixed findings.
- Do not recommend production infrastructure.

Focus on actual code behavior, not hypothetical features.

Respond in English, MAXIMUM 300 WORDS.

Required format:

1. Overall: PASS / PASS WITH LIMITATIONS / FAIL
2. Remaining Findings: maximum 3
   For each: code issue, impact, minimal fix
3. Human-Controlled Decisions: maximum 3 bullets
4. Final Recommendation: one sentence

Be concise. No introductory explanation.
Do not execute or approve external actions.
"""

OBSERVED_RESULTS = """
Revised Day 64 local Python tests:

Both normal execution and python -O completed successfully.

Verified locally:
- Criticality and capacity checks
- Rulebook provenance
- Ranking changes under proposed weights
- Missing evidence clarification
- Unverified critical item escalation
- Critical capacity shortfall with clarification
- Negative capacity rejection
- Boolean and float hours rejection
- Boolean weight rejection
- Decimal weights accepted

Final local output:
All Day 64 tests passed.
Human retains final allocation and commitments.

Important:
All data and evidence references are synthetic.
Rulebook is a draft, not production-approved.
No external actions occurred.
"""


def main():
    api_key = os.environ.get("SAKANA_API_KEY")

    if not api_key:
        raise SystemExit(
            "SAKANA_API_KEY is not set in this terminal."
        )

    source_code = SOURCE.read_text(encoding="utf-8")

    client = OpenAI(
        base_url="https://api.sakana.ai/v1",
        api_key=api_key,
        max_retries=0,
        timeout=120.0,
    )

    response = client.responses.create(
        model="fugu",
        instructions=INSTRUCTIONS,
        input=(
            "REVISED DAY 64 SOURCE:\n\n"
            + source_code
            + "\n\nOBSERVED RESULTS:\n\n"
            + OBSERVED_RESULTS
        ),
        max_output_tokens=8000,
    )

    print("\n=== DAY 64 FINAL FUGU REVIEW ===\n")
    print("Response status:", response.status)
    print("Incomplete details:", response.incomplete_details)
    print()
    print(response.output_text or "No review text returned.")

    if response.status != "completed":
        raise RuntimeError(
            "Review incomplete. Do not accept as final."
        )

    if not response.output_text:
        raise RuntimeError("Review returned no text.")

    print("\nFinal review completed — no actions authorized.")


if __name__ == "__main__":
    main()
