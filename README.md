# Course Waitlist

A Python standard-library, in-memory service and JSON-lines CLI for one course offering. Python 3.10 or newer is required. No installation or credentials are needed.

## Run

From this directory:

```sh
python -m course_waitlist --capacity 1
```

Send one JSON object per line. Example session:

```json
{"action":"add_learner","learner":"ada","eligible":true}
{"action":"add_learner","learner":"ben","eligible":true}
{"action":"enroll","learner":"ada"}
{"action":"enroll","learner":"ben"}
{"action":"drop","learner":"ada"}
{"action":"status"}
```

The drop result reports `{"status":"dropped","promoted":["ben"]}`. `status` returns capacity, enrolled learners, waitlist order, and prerequisite facts. Input and output use JSON booleans (`true`/`false`). End input with Ctrl+Z then Enter on Windows, or Ctrl+D on Unix.

The sample input and observed output are saved in `examples/sample_input.jsonl` and `examples/sample_output.jsonl`. To replay the sample in a Unix shell:

```sh
python -m course_waitlist --capacity 1 < examples/sample_input.jsonl
```

In Windows PowerShell, run:

```powershell
cmd /c "python -m course_waitlist --capacity 1 < examples\sample_input.jsonl"
```

To run the focused tests:

```sh
python -m unittest discover -s tests -v
```

The observed test output is saved in [TEST_RESULTS.md](TEST_RESULTS.md).

See [DESIGN.md](DESIGN.md) for the service contract, assumptions, and limits and [AI_USE.md](AI_USE.md) for the AI prompt and verification record.
