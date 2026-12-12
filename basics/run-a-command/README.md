# Run a command

Everything about running one command: a shell line or an argv list, environment variables, a
working directory, standard input, exit codes and timeouts.

## What it shows

- `run` with a shell command line, and with an argv list that no shell interprets.
- `env`, `workdir` and `stdin`.
- A non-zero exit code comes back as a result with its stderr; it does not throw.
- A command that runs past its timeout is ended and reported as `timedOut`.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
python3 main.py
```

## Expected output

```text
hello sandscale from /workspace/app
no $shell here
lines on stdin: 3
exit code 3, stderr: oops
timed out: true
```
