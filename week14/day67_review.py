
"""Day 67 — Final Independent AI Review."""

import os
from pathlib import Path
from openai import OpenAI


SOURCE = Path(__file__).with_name("day67.py")

INSTRUCTIONS = """
You are an independent Python and AI Governance reviewer.

Review the revised Day 67 decision-ready recommendation prototype.

Design principles:
- Shared project context before prioritization.
- Gross profit efficiency and quantitative scoring.
- Evidence quality evaluated separately from scores.
- Mandatory technical and legal issues override ordinary scoring.
- Preserve existing commitments.
- Final resource allocation remains with the Human Lead.
- KISS: Keep decisions and execution simple.

Review:
1. Verify whether previous findings F1 and F2 are resolved.
2. Scoring logic and resource feasibility.
3. Evidence quality and decision deadlines.
4. Mandatory exceptions and recommendation consistency.
5. Human authority, input validation and audit.

Identify only material defects in actual code behavior.
Distinguish defects from acknowledged prototype limitations.
Avoid unnecessary features or refactoring.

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
Normal Python: 18/18 PASS.
Optimized Python (-O): 18/18 PASS.

- Action selection: 9/9
- Input validation: 4/4
- Score and gross profit efficiency: PASS
- Evidence request retained: PASS
- Schedule-only clarification: PASS
- Schedule request retained at deadline: PASS
- Human authority: PASS
- Audit records: 15 in both modes.

Previous review findings:
- F1: OverflowError handling added.
- F2: schedule_requests added.
- F3: Documentation clarification only.

Verify whether F1 and F2 are resolved.
Identify any remaining material defects.

Limitations:
- Synthetic project data.
- Approved scoring results supplied as inputs.
- Evidence authentication not implemented.
- Schedule feasibility supplied as input.
- Single-project selection only.
- No Jira integration or autonomous LLM reasoning.
- In-memory audit records.

No external actions or resource allocation executed.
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
            "DAY 67 REVISED SOURCE:\n\n"
            + source_code
            + "\n\nOBSERVED RESULTS:\n\n"
            + OBSERVED_RESULTS
        ),
        max_output_tokens=8000,
    )

    print("\n=== DAY 67 FINAL INDEPENDENT AI REVIEW ===\n")
    print("Response status:", response.status)
    print("Incomplete details:", response.incomplete_details)
    print()
    print(response.output_text or "No review text returned.")

    if (response.status != "completed"
            or response.incomplete_details is not None):
        raise RuntimeError("Review incomplete.")

    if not (response.output_text or "").strip():
        raise RuntimeError("Review returned no text.")

    print("\nReview completed — no actions authorized.")


if __name__ == "__main__":
    main()
