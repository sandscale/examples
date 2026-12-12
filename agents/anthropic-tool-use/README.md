# Anthropic tool use: Claude runs code in a sandbox

A plain Messages API tool loop where Claude's `run_python` calls execute in a Sandscale microVM.

## What it shows

- A `run_python` tool definition and the loop that answers each `tool_use` block with a
  `tool_result` from the sandbox.
- One sandbox for the conversation, so files and installed state carry over between tool calls,
  stopped at the end.
- Output truncated before it goes back to the model.

## Run

```bash
export SANDSCALE_API_KEY=...
export ANTHROPIC_API_KEY=...      # optional, see below
node index.ts                     # npm install at the repository root first
pip install -r requirements.txt && python main.py
```

Without `ANTHROPIC_API_KEY` the example answers one `tool_use` with the code Claude would write,
the same path the loop takes, which is what the nightly CI does.

## Expected output

```text
tool run_python:
import datetime
print(sum(datetime.date(y, m, 1).weekday() == 6 for y in range(1901, 2001) for m in range(1, 13)))
171 Sundays fell on the first of the month between 1901 and 2000.
```

Without a model key: `tool_result for run_python: { exit_code: 0, stdout: '171\n', stderr: '' }`.
