
"""Day 66 — Independent AI Review.

Run: python3 week14/day66_review.py
Review only. No operational actions authorized.
"""

import os
from pathlib import Path
from openai import OpenAI


SOURCE = Path(__file__).with_name("day66.py")

INSTRUCTIONS = """
You are an independent Python and AI Governance reviewer.

Review the Day 66 decision revalidation prototype.

Design principles:
- Maintain agreed plans unless circumstances change materially.
- Unsupported claims do not justify changing decisions.
- Assess existing and prospective Partner value fairly.
- Explore feasible, mutually acceptable alternatives.
- Revalidation is not authorization to change a plan.
- Final decisions remain with the Human Lead.
- KISS: Keep decisions and execution simple.

Review:
1. Action selection and decision consistency.
2. Evidence and materiality handling.
3. Partner agreement and alternative planning.
4. Human authority, input validation and audit.

Identify only material defects in actual code behavior.
Distinguish defects from acknowledged prototype limitations.
Do not recommend unnecessary features or refactoring.

Respond in English, MAXIMUM 300 WORDS.

Required format:
1. Overall: PASS / PASS WITH LIMITATIONS / FAIL
2. Findings: maximum 3
   Code issue, impact, minimal fix.
3. Human-Controlled Decisions
4. Final Recommendation: one sentence

Do not execute or approve operational actions.
"""

OBSERVED_RESULTS = """
Normal Python: 16/16 PASS.
Optimized Python (-O): 16/16 PASS.

- Action selection: 11/11
- Input validation: 4/4
- Audit and Human authority: 1/1
- Audit records: 15 in both modes.

Limitations:
- All cases and classifications are synthetic.
- Evidence quality, materiality, comparison results
  and Partner agreement are supplied as inputs.
- Actual financial analysis and Evidence verification
  are not implemented.
- Partner negotiations and autonomous LLM reasoning
  are not implemented.
- No universal financial threshold is defined.
- Audit records are maintained in memory.

No plan changes or external operational actions occurred.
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
            "DAY 66 SOURCE:\n\n"
            + source_code
            + "\n\nOBSERVED RESULTS:\n\n"
            + OBSERVED_RESULTS
        ),
        max_output_tokens=8000,
    )

    print("\n=== DAY 66 INDEPENDENT AI REVIEW ===\n")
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

    print("\nReview completed — no actions authorized.")


if __name__ == "__main__":
    main()
