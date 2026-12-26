# Support Knowledge Assistant (Task 02)

A command-line assistant that retrieves a reference record for a question and answers only from that record. All data is **synthetic**.

## Run it
Python 3.8+, standard library only. No API key or internet needed.

    python src/assistant.py                      # chat
    python src/assistant.py "How do I reset access?"
    python src/run_tests.py                      # tests and outputs

## Model
TF-IDF vectors with cosine similarity, built from the knowledge base. It is a retrieval model, not a large language model. Answers are copied from a record, so it cannot invent text.

## Original-to-output workflow

```mermaid
flowchart LR
    A[practice-data.csv: 24 rows] --> B[Reject rows with missing fields]
    B --> C[Merge duplicates: 3 entries]
    C --> D[TF-IDF index]
    Q[Question] --> E{Empty or about another person?}
    E -->|yes| X[Abstain]
    E -->|no| D
    D --> F{Score at least 0.30 and coverage above 50%?}
    F -->|no| X
    F -->|yes| G[Record's action, answer and case IDs]
```

## Files
| Path | Purpose |
|---|---|
| `data/` | Input data and data dictionary |
| `src/assistant.py` | Assistant |
| `src/run_tests.py` | Tests |
| `output/knowledge-base.csv` | Merged entries with source case IDs |
| `output/predictions.csv` | Result for all 24 rows |
| `output/validation-results.csv`, `output/test-log.txt` | Validation evidence |

## Results
- 7 of 8 tests pass.
- **T08 fails:** "I cannot log in" should reach the password reset answer, but the words do not appear in the knowledge base, so it abstains.
- 24/24 practice rows give the expected action. This is **not** an accuracy measure: the knowledge base was built from the same rows, and there are only 3 different questions.

## Assumptions
- No earlier task output was available, so a small baseline (the merged knowledge base) was rebuilt from the supplied input.
- "route to support" returns the reference answer and flags the hand-off. It does not create a ticket.
- Input rows are not edited. Duplicates are merged only in the output.
- Test questions marked SYNTHETIC were written for this project.

## Limitations
- Matches words, not meaning: synonyms and spelling mistakes can cause abstention.
- English only.
- The other-person check is a simple keyword rule, not access control. It can over-block or be bypassed.
- Thresholds were chosen by hand on very little data.
- Word overlap can still match a different request (for example, a negated question).
