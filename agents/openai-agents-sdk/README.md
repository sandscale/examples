# OpenAI Agents SDK: a code interpreter in a sandbox

Give an OpenAI Agents SDK agent a `run_python` tool whose code runs in a Sandscale microVM, not
in your process.

## What it shows

- A `@function_tool` that writes the model's code to the sandbox and runs it, returning exit
  code, stdout and stderr (truncated, so a long output does not flood the context).
- One sandbox per agent session (`builtin:datascience`: pandas, numpy and matplotlib, no network),
  stopped when the session ends.
- The model never runs code on your machine and the sandbox holds none of your credentials.

## Run

```bash
export SANDSCALE_API_KEY=...
export OPENAI_API_KEY=...        # optional, see below
pip install -r requirements.txt
python main.py
```

Without `OPENAI_API_KEY` the example calls the same tool through the Agents SDK
(`on_invoke_tool`) with the code a model would write, which is what the nightly CI does.

## Expected output

With a model key:

```text
agent: The standard deviation of the first 1000 primes is 2342.92.
```

Without one:

```text
tool schema: ['code']
run_python -> {'exit_code': 0, 'stdout': '2342.92\n', 'stderr': ''}
Set OPENAI_API_KEY to let the agent write and run the code itself.
```

The Python SDK also ships a full sandbox client for the Agents SDK's `SandboxAgent`
(`sandscale.integrations.openai_agents`), which runs the agent's shell and file tools in Sandscale.
