
"""Day 68 — Independent AI Re-review."""

import os
from pathlib import Path
from openai import OpenAI


SOURCE = Path(__file__).with_name("day68.py")

INSTRUCTIONS = """
You are an independent Python and AI Governance reviewer.

Review the revised Day 68 beta prototype.

Design principles:
- Reproducible quantitative scoring.
- Separate market reach from confirmed demand.
- Confirmed interest earns an intentional demand premium.
- Increasing confirmed interest must never reduce the score
  when other inputs remain unchanged.
- Separate business value from Evidence quality.
- Use only approved and effective scoring rules for formal assessments.
- Isolate preview outcomes from formal actions.
- Suppress duplicate proposals without blocking valid new proposals.
- Preserve Human authority.

Verify previous findings:
- F1: Duplicate fingerprint and audit traceability.
- F2: Future formal assessment dates.
- F3: Preview action and audit isolation.
- F4: Confirmed interest beyond target reduced the score.
- F5: Evidence classification missing from scored results.

Review:
1. Verify whether F1 through F5 are resolved.
2. Check scoring monotonicity, caps and rounding.
3. Check Evidence visibility in every assessment outcome.
4. Check version selection and effective dates.
5. Check exact 5% and 20% thresholds.
6. Check Human authority and audit behavior.

Identify only remaining material defects in actual code behavior.
Distinguish defects from acknowledged beta limitations.
Provide concrete failing examples where possible.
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
Normal Python: 40/40 PASS.
Optimized Python (-O): 40/40 PASS.
Audit records: 79 in both modes.

Previous findings:
- F1: Benchmark ID and period end included in fingerprint.
- F2: Future formal assessment dates rejected.
- F3: Preview actions and audit records isolated.
- F4: Market reach and confirmed demand scored separately.
  All 41 interest counts from 0 to 40 tested.
  Scores never decreased as confirmed interest increased.
- F5: Evidence classification added to every assessment result.

Revised Q2 strategic scoring:
- F: 11.38/20
- G: 15.30/20

Q3:
- Approved v1: D 76, E 74
- Unapproved v2 preview: D 64, E 65
- D with all 40 Partners interested remains at 76.

Change thresholds:
- Below 5%: RECORD_ONLY
- 5% to below 20%: QUEUE_QUARTERLY_REPORT
- 20% or above: PROPOSE_REVIEW

Beta limitations:
- Synthetic data and approval records.
- Provisional targets, weights and thresholds.
- Timeline and Business Impact points supplied as inputs.
- No Evidence or approval authentication.
- Local system clock is trusted.
- Period comparability supplied as input.
- No autonomous LLM reasoning.
- No actual quarterly report delivery.
- In-memory audit and duplicate suppression.
- Tacit knowledge remains to be formalized.

Real scoring rule changes require Human approval.
No resource allocation, rule activation,
or external operational actions occurred.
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
            "DAY 68 REVISED SOURCE:\n\n"
            + source_code
            + "\n\nOBSERVED RESULTS:\n\n"
            + OBSERVED_RESULTS
        ),
        max_output_tokens=8000,
    )

    print("\n=== DAY 68 INDEPENDENT AI RE-REVIEW ===\n")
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
