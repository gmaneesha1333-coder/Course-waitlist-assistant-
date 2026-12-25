# Test results

Command run from the project directory:

```sh
python -m unittest discover -s tests -v
```

Observed output:

```text
test_capacity_and_duplicate_requests (test_service.CourseWaitlistTests.test_capacity_and_duplicate_requests) ... ok
test_concurrent_enrollment_does_not_overfill (test_service.CourseWaitlistTests.test_concurrent_enrollment_does_not_overfill) ... ok
test_fifo_promotion (test_service.CourseWaitlistTests.test_fifo_promotion) ... ok
test_invalid_and_repeated_drops_leave_state_intact (test_service.CourseWaitlistTests.test_invalid_and_repeated_drops_leave_state_intact) ... ok
test_prerequisite_and_retained_ineligible_waiter (test_service.CourseWaitlistTests.test_prerequisite_and_retained_ineligible_waiter) ... ok
test_waitlisted_learner_cannot_drop_an_enrollment (test_service.CourseWaitlistTests.test_waitlisted_learner_cannot_drop_an_enrollment) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.006s

OK
```

All six tests passed. The sample CLI run is saved in `examples/sample_input.jsonl` and `examples/sample_output.jsonl`.
