# Test results as data

Run a test suite in a sandbox and get the results as JSON: how many passed and failed, and for
each failure its name, file, line and message. Feed that to an agent, a dashboard or a PR
comment instead of scraping logs.

## What it shows

- `go test -json` in a `builtin:go` sandbox, the report written to a file.
- `GET /api/v1/sandbox/instances/{id}/test-results?path=/workspace/report.json`, which parses it
  on the server. The same route reads JUnit XML (pytest `--junitxml`, Gradle, Maven, jest-junit),
  pytest-json-report and Jest or Vitest JSON; the format is detected from the file.
- For a command you ran with a run id, `GET /api/v1/sandbox/runs/{id}/test-results` parses its
  output instead.

The Go project is in [`project/`](project): two of its five table tests fail on purpose.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts      # TypeScript
python3 main.py    # Python
```

## Expected output

```text
go test exit code: 1
3/5 passed, 2 failed
  FAIL TestTotal/rounds_up at cart_test.go:21: Total([199], 15) = 170, want 169
  FAIL TestTotal/never_negative at cart_test.go:21: Total([50], 150) = -25, want 0
```
