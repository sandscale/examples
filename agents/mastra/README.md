# Mastra: an agent tool that runs code in a sandbox

A Mastra `createTool` whose `execute` runs Python in a Sandscale microVM, attached to a Mastra
`Agent`.

## What it shows

- `createTool({ id, inputSchema, outputSchema, execute })` backed by one `builtin:python` sandbox.
- A Mastra `Agent` with the tool; `agent.generate(...)` lets the model compute an answer instead
  of guessing it.
- The sandbox is stopped when the program ends.

## Run

```bash
export SANDSCALE_API_KEY=...
export OPENAI_API_KEY=...     # optional, see below
npm install                   # at the repository root
node index.ts
```

Without `OPENAI_API_KEY` the example runs the same tool's `execute` with the code a model would
write, which is what the nightly CI does.

## Expected output

```text
agent: The 50th Fibonacci number is 12586269025.
```

Without a model key: `run-python -> { exitCode: 0, stdout: '12586269025\n', stderr: '' }`.
