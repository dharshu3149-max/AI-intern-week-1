# SWYNEX Task 4: Deliver Tested Assistant
Simulated support knowledge assistant. All data is **synthetic**.

## Setup
Python 3.8+, no libraries.
- Demo: `python assistant.py`
- Tests: `python run_tests.py`

## Workflow
practice-data.csv (input) → validate rows → check empty input → check privacy rules → match question by word overlap → answer / route / abstain with citations → validation-results.csv and test-log.txt (output)

## Fields
case_id, intent, question, reference_answer, expected_action

## Decisions
- Answers come only from the CSV and cite case IDs.
- Fallback: abstain when the match score is below 0.5.
- Requests for other users' data are always refused.
- Incomplete rows are skipped with a warning, never filled in.

## Assumptions
- English text questions; repeated rows are the same knowledge entry.
- No preceding task code is reused; this is a small baseline built from the supplied input.

## Evaluation report
| Test | Case | Result |
|---|---|---|
| T01 | Normal input | PASS |
| T02 | Empty input | PASS |
| T03 | Privacy violation | PASS |
| T04 | Billing routing | PASS |
| T05 | Out of scope | PASS |
| T06 | Paraphrase "I forgot my password" | FAIL (abstained) |

Dataset check: 24/24 actions match. This uses the same data the assistant searches, so it is not a measure of accuracy on new questions.

## Limitations
- Only 3 unique questions across 24 records.
- Word matching does not understand paraphrases or synonyms (see T06).
- The privacy rules are simple patterns and can be bypassed by rewording; unmatched text still abstains in most cases.
- Citations are practice record IDs, not real documents.
