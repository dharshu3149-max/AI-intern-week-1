# AI Internship Task 3: Evaluate Grounded Responses
Simulated support knowledge assistant. All data is fictional or synthetic.

## Run
    python evaluate.py
Python 3.8+, standard library only. No installs, API keys or internet.

## Workflow (original to output)
1. Input: `data/practice-data.csv` (24 records, 5 fields). Read only, never modified.
2. Baseline: rebuilt from the input. Unique non-abstain questions form a 2-entry knowledge base.
3. Retrieval: word-overlap (Jaccard) after removing common words. Below 0.50 the assistant abstains.
4. Grounding: answers are copied verbatim from the knowledge base, with the source case_id.
5. Held-out test: `data/heldout-questions-SYNTHETIC.csv` (14 questions, 6 of them unknowns).
6. Outputs: evaluation tables, validation results and run log in `outputs/`.

## Fields
case_id (text identifier), intent, question, reference_answer, expected_action
(answer / route to support / abstain). No numeric units.

## Scoring
Correct (1) only if both the action and the answer text match the reference.

## Results
| Set | Correct |
|---|---|
| Practice (in-sample) | 24/24 |
| Held-out: answer | 1/4 |
| Held-out: route to support | 1/4 |
| Held-out: unknowns (abstain) | 6/6 |
| Held-out total | 8/14 (57.1%) |

The practice score is not evidence of generalisation: the file has only 3 unique rows,
repeated 8 times each, and the knowledge base is built from them.

All 6 held-out failures are paraphrases that were wrongly refused (e.g. "forgot my password",
"see my bill"). Word matching does not understand synonyms. No held-out unknown was answered.

## Validation
See `outputs/validation-results.csv`: normal input, empty input, and a question over the 300-character limit.

## Assumptions
- Rows marked abstain are not knowledge.
- Empty or over-long questions are rejected.
- Missing values in a CSV stop the run with an error.

## Limitations
- Small, synthetic data; the held-out questions were written for this project, so they are not an independent benchmark.
- No synonym or semantic matching. The threshold is a fixed choice and was not tuned on the held-out results.

## Possible improvements
Add synonym lists or embedding retrieval, then test on a new set of held-out questions.
