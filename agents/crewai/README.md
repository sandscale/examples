# CrewAI: a code interpreter tool in a sandbox

A CrewAI tool that runs an agent's Python in a Sandscale microVM.

## What it shows

- `@tool("Run Python")` backed by one `builtin:datascience` sandbox (pandas and numpy, no network).
- A one-agent crew whose analyst computes the answer instead of guessing it.
- The sandbox is stopped when the crew is done.

## Run

```bash
export SANDSCALE_API_KEY=...
export OPENAI_API_KEY=...     # optional, see below
pip install -r requirements.txt
python main.py
```

Without `OPENAI_API_KEY` the example runs the same CrewAI tool with the code the agent would
write, which is what the nightly CI does.

## Expected output

```text
crew: 51.49
```

Without a model key: `Run Python -> {'exit_code': 0, 'stdout': '51.4468085106383\n', 'stderr': ''}`.
