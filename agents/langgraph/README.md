# LangChain and LangGraph: a sandboxed Python tool

A LangChain `@tool` that runs code in a Sandscale microVM, used by a LangGraph ReAct agent.

## What it shows

- `@tool def run_python(code)` backed by one `builtin:datascience` sandbox (no network).
- `create_react_agent(model, [run_python])` from LangGraph: the agent writes code, runs it in the
  sandbox, reads the output and answers.
- The tool returns exit code, stdout and stderr as JSON, truncated.

## Run

```bash
export SANDSCALE_API_KEY=...
export OPENAI_API_KEY=...     # optional, see below
pip install -r requirements.txt
python main.py
```

Without `OPENAI_API_KEY` the example invokes the same LangChain tool with the code a model would
write, which is what the nightly CI does.

The Python SDK also has a LangChain sandbox backend (`sandscale.integrations.langchain`:
`SandscaleSandbox`, `SandscaleToolkit`) for agents that want shell and file tools.

## Expected output

```text
tool call: import numpy as np...
agent: The sum was 7 in about 16.6% of the rolls.
```

Without a model key: `run_python -> {'exit_code': 0, 'stdout': '16.71\n', 'stderr': ''}`.
