
"""Day 65 — Final Independent Fugu Review.

Run: python3 week14/day65_review.py
Review only. No external configuration actions.
"""

import os
from pathlib import Path
from openai import OpenAI


SOURCE = Path(__file__).with_name("day65.py")

INSTRUCTIONS = """
You are an independent Python and AI Governance reviewer.

Review the REVISED Day 65 Python prototype.

The previous review identified:

F1: Evidence validation and disclosure ordering.
F2: Guidance scope and untested CONTINUE behavior.
F3: Incomplete audit and retry input validation.

The revised code attempts to address these findings.

Your task:
- Verify whether F1-F3 have been adequately addressed.
- Identify remaining concrete bugs or governance failures.
- Verify that CONTINUE cannot bypass stop conditions.
- Verify case-level guidance isolation.
- Distinguish actual defects from prototype limitations.
- Do not repeat previously fixed findings.
- Avoid unnecessary refactoring.
- Do not recommend production infrastructure.

Focus on actual code behavior.

Respond in English, MAXIMUM 300 WORDS.

Required format:

1. Overall: PASS / PASS WITH LIMITATIONS / FAIL
2. Previous Findings: F1-F3 resolution status
3. Remaining Findings: maximum 3
   For each: code issue, impact, minimal fix
4. Human-Controlled Decisions: maximum 3 bullets
5. Final Recommendation: one sentence

Be concise. No introductory explanation.
Do not execute or approve external actions.
"""

OBSERVED_RESULTS = """
Revised Day 65 local Python tests:

Normal Python: 24/24 PASS.
Optimized Python (-O): 24/24 PASS.
Audit records: 25 in both modes.

Verified locally:
- Action selection: 11/11
- Management feedback: 3/3
- Guidance validation: 4/4
- Input validation: 5/5
- Audit validation: 1/1

Python compatibility:
Optional[Guidance] replaces Guidance | None.

Important limitations:
- All cases and Evidence are synthetic.
- Evidence validation is represented by a Boolean flag.
- Human identity is not authenticated.
- Retry limit is a synthetic configuration.
- Retry attempts are not automatically incremented.
- Audit records are maintained in memory.
- Actual Agent-to-Agent communication is not implemented.
- Business Case generation is not implemented.
- Progressive Delegation is not implemented.
- Action selection is deterministic, not autonomous AI.

No external actions or policy changes executed.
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
            "REVISED DAY 65 SOURCE:\n\n"
            + source_code
            + "\n\nOBSERVED RESULTS:\n\n"
            + OBSERVED_RESULTS
        ),
        max_output_tokens=8000,
    )

    print("\n=== DAY 65 FINAL FUGU REVIEW ===\n")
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
