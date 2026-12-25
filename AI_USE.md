# AI prompt and use record

## Prompt received

> Build a AI assistant for Engineering Assessment: Course Waitlist with the below document. Don't hallucinate or come to any conclusion and follow the steps as mentioned in the document and share me the output project.

The attached assessment asks for one-offering enrollment, dropping, FIFO promotion, focused tests, a design specification, setup instructions, and an AI prompt/use record. No starter project was present in the provided workspace, so the documented in-memory fallback was selected.

## AI contribution and review

The assistant proposed and wrote the service boundary, JSON-lines CLI, tests, and documentation. The design suggestion to retain an ineligible waiter in place and scan for the earliest eligible learner was **accepted** as an explicit policy allowed by the assessment. The suggestion to add a small eligibility-update operation was **edited into scope** so the otherwise hard-to-reach promotion-time prerequisite change can be exercised and a newly eligible waiter can fill an open seat. No frontend, database, or configurable policy engine was added.

The implementation was reviewed against the assessment's six behavioral acceptance criteria: available and full capacity, duplicates, FIFO promotion, prerequisite failure and skipped ineligible waiter, invalid and repeated drops, and concurrent capacity safety. `tests/test_service.py` checks these behaviors through public operations. On the submitted project, `python -m unittest discover -s tests -v` completed with 6 tests passing. A JSON-lines CLI run registered two learners, enrolled one, waitlisted the other, dropped the enrolled learner, and returned the waiting learner as promoted. This record does not claim an external model response or test result that was not observed.
