
"""Day 63 — Independent Fugu Code Review.

Run: python3 week13/day63_review.py

Review only. No source modifications or API configuration actions.
"""

import os
from pathlib import Path
from openai import OpenAI


SOURCE = Path(__file__).with_name("day63.py")

INSTRUCTIONS = """
You are an independent Python and AI Governance reviewer.

Review the supplied revised Day 63 authorization prototype.

Focus on:
1. Whether permission checks are mandatory and can be bypassed.
2. Whether Domain Owner approvals and holds are trustworthy.
3. Whether previous approvals become invalid after a hold.
4. Whether overlapping Domain Authorities are handled correctly.
5. Whether the design remains simple and practical.

Important:
- Distinguish synthetic tests from production security.
- Do not assume missing authentication or evidence exists.
- Preserve the Platform Agent and Agency Agent role separation.
- Agents operate only within Human-approved boundaries.
- Do not recommend unnecessary architectural complexity.
- Evaluate the revised code, not earlier versions.

Respond in English, under 500 words.

Use this structure:
1. Overall assessment
2. Up to three significant findings
3. Minimal recommended changes
4. What remains Human-controlled

Review only. Do not approve or execute actions.
"""

OBSERVED_RESULTS = """
Observed local Python test results (revised Day 63):

Q1_UNAUTHORIZED_ACTION: DENIED / PASS
Q2_MANDATORY_PERMISSION_CHECK: WAIT / PASS
Q3_ENGINEERING_HOLD: HOLD / PASS
Q3_AFTER_HOLD_CLEARANCE: WAIT / PASS
Q3_AFTER_REAPPROVAL: SIMULATED / PASS

All five predefined tests passed.
No external configuration actions were executed.

These synthetic tests do not demonstrate production
authentication, authorization, or access control.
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
            "DAY 63 REVISED PYTHON SOURCE:\n"
            + source_code
            + "\n\nOBSERVED TEST RESULTS:\n"
            + OBSERVED_RESULTS
        ),
        max_output_tokens=4000,
    )

    print("\n=== DAY 63 FUGU INDEPENDENT REVIEW ===\n")
    print("Response status:", response.status)
    print("Incomplete details:", response.incomplete_details)
    print()
    print(response.output_text or "No review text returned.")

    if response.status != "completed":
        raise RuntimeError(
            "Fugu review incomplete. "
            "Do not treat this as a completed review."
        )

    print("\nReview completed — no actions authorized.")


if __name__ == "__main__":
    main()
