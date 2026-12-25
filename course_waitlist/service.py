"""Enrollment and FIFO promotion for one course offering."""

from threading import RLock


class CourseWaitlist:
    def __init__(self, capacity: int):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self._eligible: dict[str, bool] = {}
        self._enrolled: list[str] = []
        self._waiting: list[str] = []
        self._lock = RLock()

    @staticmethod
    def _valid_id(learner_id: object) -> bool:
        return isinstance(learner_id, str) and bool(learner_id.strip())

    def add_learner(self, learner_id: str, eligible: bool) -> dict:
        with self._lock:
            if not self._valid_id(learner_id) or type(eligible) is not bool:
                return {"status": "invalid_request"}
            if learner_id in self._eligible:
                return {"status": "already_registered"}
            self._eligible[learner_id] = eligible
            return {"status": "registered"}

    def set_eligibility(self, learner_id: str, eligible: bool) -> dict:
        """Update the prerequisite fact; fill any open seat from the queue."""
        with self._lock:
            if not self._valid_id(learner_id) or type(eligible) is not bool:
                return {"status": "invalid_request"}
            if learner_id not in self._eligible:
                return {"status": "unknown_learner"}
            self._eligible[learner_id] = eligible
            promoted = self._promote_open_seats()
            return {"status": "eligibility_updated", "promoted": promoted}

    def enroll(self, learner_id: str) -> dict:
        with self._lock:
            if not self._valid_id(learner_id):
                return {"status": "invalid_request"}
            if learner_id not in self._eligible:
                return {"status": "unknown_learner"}
            if learner_id in self._enrolled:
                return {"status": "already_enrolled"}
            if learner_id in self._waiting:
                return {"status": "already_waitlisted"}
            if not self._eligible[learner_id]:
                return {"status": "prerequisite_not_met"}
            self._promote_open_seats()
            if len(self._enrolled) < self.capacity:
                self._enrolled.append(learner_id)
                return {"status": "enrolled"}
            self._waiting.append(learner_id)
            return {"status": "waitlisted", "position": len(self._waiting)}

    def drop(self, learner_id: str) -> dict:
        with self._lock:
            if not self._valid_id(learner_id):
                return {"status": "invalid_request"}
            if learner_id not in self._eligible:
                return {"status": "unknown_learner"}
            if learner_id not in self._enrolled:
                return {"status": "not_enrolled"}
            self._enrolled.remove(learner_id)
            promoted = self._promote_open_seats()
            return {"status": "dropped", "promoted": promoted}

    def _promote_open_seats(self) -> list[str]:
        promoted = []
        while len(self._enrolled) < self.capacity:
            index = next((i for i, learner in enumerate(self._waiting)
                          if self._eligible[learner]), None)
            if index is None:
                break
            learner = self._waiting.pop(index)
            self._enrolled.append(learner)
            promoted.append(learner)
        return promoted

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "capacity": self.capacity,
                "enrolled": list(self._enrolled),
                "waitlist": list(self._waiting),
                "eligibility": dict(self._eligible),
            }
