import threading
import unittest

from course_waitlist import CourseWaitlist


class CourseWaitlistTests(unittest.TestCase):
    def test_capacity_and_duplicate_requests(self):
        course = CourseWaitlist(1)
        for learner in ("a", "b"):
            self.assertEqual(course.add_learner(learner, True)["status"], "registered")
        self.assertEqual(course.enroll("a")["status"], "enrolled")
        self.assertEqual(course.enroll("a")["status"], "already_enrolled")
        self.assertEqual(course.enroll("b"), {"status": "waitlisted", "position": 1})
        self.assertEqual(course.enroll("b")["status"], "already_waitlisted")
        self.assertEqual(course.snapshot()["enrolled"], ["a"])
        self.assertEqual(course.snapshot()["waitlist"], ["b"])

    def test_fifo_promotion(self):
        course = CourseWaitlist(1)
        for learner in ("a", "b", "c"):
            course.add_learner(learner, True)
            course.enroll(learner)
        self.assertEqual(course.drop("a"), {"status": "dropped", "promoted": ["b"]})
        self.assertEqual(course.drop("b"), {"status": "dropped", "promoted": ["c"]})
        self.assertEqual(course.snapshot()["enrolled"], ["c"])

    def test_prerequisite_and_retained_ineligible_waiter(self):
        course = CourseWaitlist(1)
        course.add_learner("a", True)
        course.add_learner("b", True)
        course.add_learner("c", True)
        course.add_learner("d", False)
        for learner in ("a", "b", "c"):
            course.enroll(learner)
        self.assertEqual(course.enroll("d")["status"], "prerequisite_not_met")
        course.set_eligibility("b", False)
        self.assertEqual(course.drop("a")["promoted"], ["c"])
        self.assertEqual(course.snapshot()["waitlist"], ["b"])
        self.assertEqual(course.drop("c")["promoted"], [])
        self.assertEqual(course.snapshot()["enrolled"], [])
        self.assertEqual(course.set_eligibility("b", True)["promoted"], ["b"])

    def test_invalid_and_repeated_drops_leave_state_intact(self):
        course = CourseWaitlist(1)
        course.add_learner("a", True)
        course.enroll("a")
        before = course.snapshot()
        self.assertEqual(course.drop("missing")["status"], "unknown_learner")
        self.assertEqual(course.drop("")["status"], "invalid_request")
        self.assertEqual(course.enroll("missing")["status"], "unknown_learner")
        self.assertEqual(course.add_learner("a", True)["status"], "already_registered")
        self.assertEqual(course.add_learner("x", 1)["status"], "invalid_request")
        self.assertEqual(course.snapshot(), before)
        self.assertEqual(course.drop("a")["status"], "dropped")
        self.assertEqual(course.drop("a")["status"], "not_enrolled")
        self.assertEqual(course.snapshot()["enrolled"], [])

    def test_waitlisted_learner_cannot_drop_an_enrollment(self):
        course = CourseWaitlist(1)
        course.add_learner("a", True)
        course.add_learner("b", True)
        course.enroll("a")
        course.enroll("b")
        self.assertEqual(course.drop("b")["status"], "not_enrolled")
        self.assertEqual(course.snapshot()["waitlist"], ["b"])

    def test_concurrent_enrollment_does_not_overfill(self):
        course = CourseWaitlist(3)
        for index in range(20):
            course.add_learner(str(index), True)
        barrier = threading.Barrier(20)
        results = []
        result_lock = threading.Lock()

        def enroll(index):
            barrier.wait()
            result = course.enroll(str(index))["status"]
            with result_lock:
                results.append(result)

        threads = [threading.Thread(target=enroll, args=(index,)) for index in range(20)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        state = course.snapshot()
        self.assertEqual(results.count("enrolled"), 3)
        self.assertEqual(results.count("waitlisted"), 17)
        self.assertEqual(len(set(state["enrolled"] + state["waitlist"])), 20)


if __name__ == "__main__":
    unittest.main()
