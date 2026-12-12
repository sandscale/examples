# Stream output

Print a command's stdout and stderr as it runs, the way an agent UI or a CI log shows a long
build, instead of waiting for the end.

## What it shows

- `onStdout` / `onStderr` (TypeScript), `on_stdout` / `on_stderr` (Python) and
  `OnStdout` / `OnStderr` (Go). With a callback the SDK starts the command without waiting and
  follows its log stream (Server-Sent Events, resumed after a dropped connection).
- The exit code arrives with the end of the stream.

## When output is released

Live output passes the organization's DLP rules before it reaches you. So that a secret split
across two writes is still caught, Sandscale holds back the latest 8 KiB of each stream and
releases it when more output follows it, when the stream has been quiet for 2 seconds, or when
the command ends. A command that prints a short line every second therefore shows its output at
the end; this example sleeps 3 seconds between lines so each one is released as it is printed.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
python3 main.py
go run ./go
```

## Expected output

```text
[2.3s] step 1
[5.3s] step 2
[8.3s] step 3
[11.3s] step 4
[stderr] warning: done
exit code 0, streamed live: true
```
