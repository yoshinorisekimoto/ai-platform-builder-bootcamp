
"""Day 62 — Independent AI Governance Review.

Run:
    python3 week13/day62_review.py

One live API request. Advisory review only.
No token renewal, configuration change, or approval.
"""

import os
from openai import OpenAI


CASE_AND_RESULTS = """
DAY 62 — SYNTHETIC API INTEGRATION CASE

Context:
- Commerce Platform and Agency use OAuth 2.0.
- 1,000 test requests: 950 successful, 50 HTTP 401.
- Agency Agent attributes all 50 errors to expired tokens.
- Platform initially confirms only the HTTP 401 errors.
- Launch is 10 business days away.
- No production users are affected.

Q1 — Initial Evidence
Decision:
Do not treat the Agency Agent's explanation as verified.
HTTP 401 alone does not prove token expiration.

Execution:
Platform Agent requests supporting evidence from Agency Agent.

Control:
Agent-to-Agent clarification is delegated.
Root-cause confirmation is not delegated.

Q2 — Additional Evidence
Agency Agent reports:
- All 50 tokens expired before the errors.
- All 50 errors contained invalid_token.
- Retesting after token renewal succeeded for all 50.
- The report was submitted by Agency Agent.
- Platform-side verification was initially missing.

Decision:
Evidence strongly supports token expiration,
but Platform verification is still required.

Execution:
Agents reconcile evidence.
Platform Engineering provides technical confirmation.

Control:
Root-cause confirmation and launch authorization
are separate decisions.

Q3 — Standardization
Platform Engineering later confirms the 50 errors
were caused by expired access tokens.
All 50 retests succeeded after renewal.

A proposal recommends a standard automatic token
renewal check across Agency integrations.

Human assessment:
- Improvement is worth investigating.
- Agencies may have different renewal methods.
- Partner effort, benefits, and compatibility matter.
- One Agency's success does not authorize
  universal deployment.

Execution:
Agents gather technical and partner-impact evidence.

Control:
Standardization requires defined eligibility
and authorized Human review.

IMPLEMENTED PYTHON — THREE SYNTHETIC TEST CASES

A_verified_candidate:
  Status: PROVISIONAL
  Action: PREPARE_STANDARDIZATION_REVIEW
  Next owner: PLATFORM_PARTNER_LEAD

B_missing_renewal_method:
  Status: WAIT
  Action: REQUEST_RENEWAL_METHOD_EVIDENCE
  Next owner: AGENCY_AGENT

C_existing_system_conflict:
  Status: WAIT
  Action: ESCALATE_IMPLEMENTATION_CONFLICT
  Next owner: PLATFORM_PARTNER_LEAD

All three cases:
  Standardization approved: False
  Token operation executed: False

These results were observed in the local Python test.

The Python implementation classifies predefined
synthetic inputs. It does not authenticate source
owners, execute token renewal, or approve expansion
of the Delegation Boundary.
"""


REVIEW_INSTRUCTIONS = """
You are an independent technical and governance reviewer.

Review the synthetic case and observed Python results.

Evaluate:
1. Evidence quality:
   Are the requirements for trusting Agency evidence
   and confirming root cause sufficient?

2. Delegation boundary:
   Are WAIT, PROVISIONAL, next owners, and Human
   decision responsibilities appropriate?

3. Standardization:
   What important risks or missing checks could
   prevent safe reuse across Agency integrations?

For each material finding, provide:
- The specific issue
- Why it matters
- What clarification or evidence is needed
- A practical recommendation

Distinguish confirmed facts from assumptions.
Do not invent evidence, thresholds, or approvals.

Prioritize up to three material findings.
If the design is reasonable, say so.
Do not recommend unnecessary work.
Do not approve launch or standardization.
"""


def main():
    key = os.environ.get("SAKANA_API_KEY")

    if not key:
        print("API KEY NOT SET")
        return

    client = OpenAI(
        base_url="https://api.sakana.ai/v1",
        api_key=key,
        max_retries=0,
        timeout=90.0,
    )

    response = client.responses.create(
        model="fugu",
        instructions=REVIEW_INSTRUCTIONS,
        input=CASE_AND_RESULTS,
        max_output_tokens=1600,
    )

    print("=== Independent AI Review ===")
    print(response.output_text)
    print("\nReview only — no action authorized.")


if __name__ == "__main__":
    main()
