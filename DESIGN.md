# Design specification

## Boundary and data

`CourseWaitlist` manages exactly one offering. A registered learner has a unique, nonblank string ID and a boolean prerequisite fact. The caller supplies that fact; this prototype does not verify transcripts. The service keeps enrolled IDs in a list, waitlisted IDs in FIFO order, and prerequisite facts in a dictionary. `snapshot()` returns copies.

The public operations are `add_learner(id, eligible)`, `set_eligibility(id, eligible)`, `enroll(id)`, `drop(id)`, and `snapshot()`. Each mutating operation returns a dictionary with a `status` string; `drop` and `set_eligibility` also return `promoted` IDs. The CLI maps one JSON object per line to these operations. Invalid input returns `invalid_request`; unknown IDs return `unknown_learner`. Repeated enrollments return `already_enrolled` or `already_waitlisted`; repeated drops return `not_enrolled`.

## Rules and invariants

- Capacity is a positive integer. At all times, `len(enrolled) <= capacity`.
- A learner occupies at most one place across enrollment and waitlist. Duplicate requests do not move queue position.
- Enrollment and waitlist entry require the prerequisite fact to be true.
- When a seat opens, scan the queue from its head and promote the earliest currently eligible learner. Keep ineligible learners in their original positions; scan past them. If none is eligible, the seat stays open.
- Eligibility can change after waitlist entry. `set_eligibility` immediately fills any open seats from the existing queue. A newly eligible, older waiter therefore has priority at the next available seat. Changing an enrolled learner's prerequisite fact does not revoke their existing seat; eligibility is enforced at enrollment and promotion.
- `drop` applies only to enrolled learners. A waitlisted learner's `drop` returns `not_enrolled` and leaves the queue unchanged.

All public operations take a single reentrant lock. Each mutation and its promotion is atomic within this Python process. There is no database or cross-process consistency. State disappears when the process exits. FIFO means order of lock acquisition for concurrent requests, not wall-clock submission order.

## Scope and follow-up risks

The prototype has no persistent store, authentication, transcript integration, cancellation of waitlist entries, or separate course catalog. The CLI accepts caller-supplied learner IDs and eligibility facts. For production use, the largest follow-up would be durable transactions and a trusted prerequisite source; neither is supplied by this assessment.
