"""JSON-lines CLI. Run: python -m course_waitlist --capacity 2"""

import argparse
import json
import sys

from .service import CourseWaitlist


def main() -> int:
    parser = argparse.ArgumentParser(description="Single-offering waitlist")
    parser.add_argument("--capacity", type=int, required=True)
    args = parser.parse_args()
    try:
        service = CourseWaitlist(args.capacity)
    except ValueError as exc:
        parser.error(str(exc))

    for line in sys.stdin:
        try:
            command = json.loads(line)
            if not isinstance(command, dict):
                result = {"status": "invalid_request"}
            else:
                action = command.get("action")
                learner = command.get("learner")
                if action == "add_learner":
                    result = service.add_learner(learner, command.get("eligible"))
                elif action == "set_eligibility":
                    result = service.set_eligibility(learner, command.get("eligible"))
                elif action == "enroll":
                    result = service.enroll(learner)
                elif action == "drop":
                    result = service.drop(learner)
                elif action == "status":
                    result = service.snapshot()
                else:
                    result = {"status": "invalid_request"}
        except (json.JSONDecodeError, TypeError):
            result = {"status": "invalid_request"}
        print(json.dumps(result), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
