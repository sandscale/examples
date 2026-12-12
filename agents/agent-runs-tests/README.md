# An agent that runs tests in a sandbox

A fix loop: the agent runs the tests in a sandbox, reads the failures as structured data (file,
line, message), edits the code and runs the tests again until they pass.

## What it shows

- Three tools: `run_tests`, `read_file`, `write_file`, all acting on one `builtin:go` sandbox.
- `run_tests` runs `go test -json` and reads the report with
  `GET /api/v1/sandbox/instances/{id}/test-results?path=...`, so the model gets
  `{"total": 2, "failed": 1, "failures": [{"name": "TestMedianEven", "file": "stats_test.go", "line": 13, ...}]}`
  instead of a wall of log.
- The tests run with no network, on a machine that is not yours.

## Run

```bash
export SANDSCALE_API_KEY=...
export ANTHROPIC_API_KEY=...      # optional, see below
pip install -r requirements.txt
python main.py
```

With `ANTHROPIC_API_KEY`, Claude drives the loop. Without it, a scripted agent makes the same tool
calls a model would (run, read the failing file, write the fix), which is what the nightly CI does.

## Expected output

```text
-> run_tests(): {"total": 2, "passed": 1, "failed": 1, "failures": [{"name": "TestMedianEven", "file": "stats_test.go", "line": 13, "message": "Median(4,1,3,2) = 3, want 2.5"}]}
-> read_file(path): package stats ...
-> write_file(path, content): wrote stats.go
final: 2/2 passed
```
