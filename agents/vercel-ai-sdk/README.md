# Vercel AI SDK: a JavaScript code tool in a sandbox

An AI SDK `tool()` whose `execute` runs the model's JavaScript in a Sandscale microVM.

## What it shows

- `tool({ description, inputSchema, execute })` with a zod schema; `execute` writes the script
  to the sandbox and runs it with `node`.
- `generateText` with `stopWhen: stepCountIs(5)` so the model can run code, read the result and
  answer.
- One `builtin:node` sandbox (no network) for the session, stopped at the end.

## Run

```bash
export SANDSCALE_API_KEY=...
export OPENAI_API_KEY=...     # optional, see below
npm install                   # at the repository root
node index.ts
```

Without `OPENAI_API_KEY` the example calls the same tool's `execute` with the code a model
would write, which is what the nightly CI does. Any AI SDK provider works in place of
`@ai-sdk/openai`.

## Expected output

```text
2 steps; answer: 6c1c0b8c0c3f...
```

Without a model key: `runJavaScript -> { exitCode: 0, stdout: '<hash>\n', stderr: '' }`.
