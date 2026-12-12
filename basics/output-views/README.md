# Output views

A failing build prints thousands of lines and the agent needs the one error. Ask for a view of
the output instead of all of it, and keep the model's context small.

## What it shows

- `"view": {"kind": "errors"}` in an exec body returns only the lines that look like errors
  (Python tracebacks, Go, Node and TypeScript, Rust, Java, C and C++, common test runners), each
  with its line number.
- `GET /api/v1/sandbox/runs/{id}/output?view=tail|head|range|search|errors` reads a view of a
  run later (or of a run that is still running).
- Views are bounded (2,000 lines, 256 KiB, 500 matches) and pass the organization's DLP rules.

Views are newer than the 1.0.0 SDKs, so this example uses the REST API.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
exit 2; {'stdout': 5000, 'stderr': 3} lines in total; errors view:
  stderr:1: Traceback (most recent call last):
  stderr:2:   File "build.py", line 42, in <module>
  stderr:3: ValueError: missing symbol: parse_config
tail of stdout: ['compiling module_4997.c ... ok', 'compiling module_4998.c ... ok', 'compiling module_4999.c ... ok']
search 'module_4242.c': 1 match at line 4243
```
