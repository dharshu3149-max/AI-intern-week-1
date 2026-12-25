# Task 01: Support intents and test cases
Swynex Technologies AI Internship. All data is fictional/synthetic.

## Files
| File | Role |
|---|---|
| practice-data.csv | Input: 24 records, 5 fields |
| run_tests.py | Validates input, builds the matrix, runs tests |
| intent_matrix.csv | Main output |
| validation_results.csv | Expected vs observed for 5 tests |
| test_log.txt | Run evidence |

## Setup and steps
Tool: Python 3 (standard library only). Run `python run_tests.py`.

1. Check each record for missing fields and allowed actions.
2. Group identical questions by intent (24 records become 3 groups of 8).
3. Run normal, empty, constraint-violation, unknown-question and full-replay tests.

## Intents
- **password reset:** answer.
- **billing question:** route to support.
- **unknown request:** abstain (never disclose another user's record).

## Assumptions
- Allowed actions: `answer`, `route to support`, `abstain`.
- Matching ignores case and extra spaces.
- Unmatched questions abstain. Missing values are not filled in.
- `SYN-001` and the test questions marked synthetic were created for testing only.

## Data issue found
The data dictionary names the fifth field `expected_answer`, but the data uses `expected_action` (as do the learning guide and its description). This project uses `expected_action`.

## Limitations
- Only 3 unique questions, so coverage is very small.
- Exact matching only: a reworded question such as "I forgot my password" will abstain.
- The full-replay test reuses the input data, so it does not show accuracy on new questions.
- This is a rule-based checker, not a trained model.

## Workflow
practice-data.csv -> validate -> group by intent -> intent_matrix.csv -> tests -> validation_results.csv
