# Quickstart

Start a sandbox, run one command in it, print the result and stop the sandbox. The same program
in TypeScript, Python and Go.

## What it shows

- Creating a sandbox from a built-in template (`builtin:python`) with a time to live.
- Running a command and reading its exit code and output.
- Stopping the sandbox in a `finally` (or after `run` in Go) so it never outlives the program.

## Run

```bash
export SANDSCALE_API_KEY=...   # from the Sandscale console, API keys
node index.ts                  # TypeScript (Node.js 22.18 or later)
python3 main.py                # Python 3.10 or later
go run ./go                    # Go 1.22 or later
```

## Expected output

```text
sandbox 30ae8ef0-... is running
stdout: 42
exit code: 0
stopped
```
