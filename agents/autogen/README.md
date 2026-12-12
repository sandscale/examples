# AutoGen: a code interpreter tool in a sandbox

An AutoGen `FunctionTool` that runs an agent's Python in a Sandscale microVM, used by an
`AssistantAgent`.

## What it shows

- An async `run_python(code)` wrapped as a `FunctionTool`, backed by one `builtin:python` sandbox.
- An `AssistantAgent` with the tool and `reflect_on_tool_use=True`, so it reads the output
  before answering.
- The sandbox is stopped at the end.

## Run

```bash
export SANDSCALE_API_KEY=...
export OPENAI_API_KEY=...     # optional, see below
pip install -r requirements.txt
python main.py
```

Without `OPENAI_API_KEY` the example calls the same tool (`run_json`) with the code a model would
write, which is what the nightly CI does.

## Expected output

```text
agent: 19 numbers below one million are palindromes in both base 10 and base 2.
```

Without a model key: `run_python -> {'exit_code': 0, 'stdout': '19\n', 'stderr': ''}`.
