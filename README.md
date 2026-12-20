# Sandscale examples

[![nightly](https://github.com/sandscale/examples/actions/workflows/nightly.yml/badge.svg)](https://github.com/sandscale/examples/actions/workflows/nightly.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![npm](https://img.shields.io/npm/v/@sandscale/sdk?label=%40sandscale%2Fsdk)](https://www.npmjs.com/package/@sandscale/sdk)
[![PyPI](https://img.shields.io/pypi/v/sandscale?label=sandscale)](https://pypi.org/project/sandscale/)
[![Go Reference](https://pkg.go.dev/badge/github.com/sandscale/sandscale-go.svg)](https://pkg.go.dev/github.com/sandscale/sandscale-go)

Runnable examples for [Sandscale](https://sandscale.dev), sandboxes for AI agents: isolated
microVMs that start in about a second, where agents run code, tests, builds and browsers without
touching your machine.

Every example is a small, complete program with a README that says what it shows, how to run it
and what it prints. A scheduled workflow is meant to run every one against production each night. Its recent nightly runs
have failed (the last run of 2026-12-20 and the runs before it), so an example may not work today: check the badge above
and [`known-issues.txt`](known-issues.txt).

## Run an example

You need an API key ([sandscale.dev](https://sandscale.dev), then **API keys** in the console),
Node.js 22.18 or later (TypeScript examples run directly with `node`), Python 3.10 or later, and
Go 1.22 or later for the Go examples.

```bash
git clone https://github.com/sandscale/examples && cd examples
export SANDSCALE_API_KEY=...          # read from the environment, never put it in code
npm install
pip install -r requirements.txt

node basics/quickstart/index.ts
python3 basics/quickstart/main.py
go run ./basics/quickstart/go
```

The agent examples run fully with a model key (`OPENAI_API_KEY` or `ANTHROPIC_API_KEY`). Without
one, they call the same sandbox tool through the framework with fixed code, which is how CI runs
them. Each agent example has its own `requirements.txt` for its framework.

## Examples

### Basics

| Example | Shows | Languages |
| --- | --- | --- |
| [quickstart](basics/quickstart) | Create a sandbox, run code, stop it | TS, Python, Go |
| [run-a-command](basics/run-a-command) | Environment, working directory, stdin, exit codes, time limits | TS, Python |
| [stream-output](basics/stream-output) | Output of a long command as it runs | TS, Python, Go |
| [upload-and-download-files](basics/upload-and-download-files) | Files in and out, small and large | TS, Python, Go |
| [snapshots](basics/snapshots) | Save `/workspace`, start new sandboxes from it | TS, Python, Go |
| [fork](basics/fork) | Copy a running sandbox, memory and processes included | TS, Python |
| [warm-pools](basics/warm-pools) | Sandboxes started ahead for instant starts | Python |
| [volumes-and-caches](basics/volumes-and-caches) | Persistent volumes and dependency caches | Python |
| [ports](basics/ports) | Reach a server inside a sandbox, privately | Python |
| [ssh](basics/ssh) | SSH into a sandbox with short-lived certificates | Python |
| [interactive-sessions](basics/interactive-sessions) | A REPL that stays open between calls | Python |
| [exec-batch](basics/exec-batch) | Many commands in one sandbox at once | TS |
| [output-views](basics/output-views) | Errors, tail and search of a huge log | Python |

### Templates

| Example | Shows | Languages |
| --- | --- | --- |
| [from-registry-image](templates/from-registry-image) | Any public container image as a template | Python |
| [from-dockerfile](templates/from-dockerfile) | Build a template from a Dockerfile | TS |
| [custom-template-with-tools](templates/custom-template-with-tools) | A template with your toolchain and scripts baked in | Python |

### Agents

| Example | Shows | Languages |
| --- | --- | --- |
| [openai-agents-sdk](agents/openai-agents-sdk) | OpenAI Agents SDK with a sandboxed code tool | Python |
| [anthropic-tool-use](agents/anthropic-tool-use) | Claude tool use running code in a sandbox | TS, Python |
| [vercel-ai-sdk](agents/vercel-ai-sdk) | Vercel AI SDK tool | TS |
| [langgraph](agents/langgraph) | LangChain tool and LangGraph ReAct agent | Python |
| [mastra](agents/mastra) | Mastra agent and tool | TS |
| [crewai](agents/crewai) | CrewAI agent and tool | Python |
| [autogen](agents/autogen) | AutoGen AgentChat tool | Python |
| [mcp-clients](agents/mcp-clients) | Sandscale MCP in Claude Desktop, Cursor and Claude Code | config, TS |
| [agent-runs-tests](agents/agent-runs-tests) | A fix loop on structured test results | Python |
| [parallel-experiments](agents/parallel-experiments) | Best-of-N, one sandbox per attempt | TS |

### Use cases

| Example | Shows | Languages |
| --- | --- | --- |
| [untrusted-pr-code](use-cases/untrusted-pr-code) | Run a pull request's tests with no network and no secrets | Python |
| [grading-submissions](use-cases/grading-submissions) | Grade code against hidden tests, one sandbox each | Python |
| [data-analysis](use-cases/data-analysis) | pandas and matplotlib, chart downloaded | Python |
| [headless-browser](use-cases/headless-browser) | Playwright and Chromium | Python |
| [docker-in-sandbox](use-cases/docker-in-sandbox) | Build and run containers inside a sandbox | Python |
| [test-results-as-data](use-cases/test-results-as-data) | Test failures as JSON with file and line | TS, Python |
| [background-jobs](use-cases/background-jobs) | Long jobs you check on later | Python |

Planned: git clone and push through your organization's GitHub connection, once it is available
to Sandscale organizations.

## Coding agents

The MCP example connects Claude Desktop, Cursor and Claude Code to Sandscale. Each person signs in
to their own coding agent and to Sandscale themselves; nothing here shares, stores or forwards a
login to Claude Code, Codex or any other vendor.

## Nightly runs

[`.github/workflows/nightly.yml`](.github/workflows/nightly.yml) runs every example one after
another against production each night (and on demand, for one example or all). It needs one
repository secret:

| Secret | Value |
| --- | --- |
| `SANDSCALE_QA_API_KEY` | An API key of a dedicated test organization, passed to the examples as `SANDSCALE_API_KEY` |

Examples that fail because of a known Sandscale issue are listed in
[`known-issues.txt`](known-issues.txt): they still run and report, without turning the run red.
Run everything locally with `scripts/run-all.sh` (or name the examples to run).

## Contributing

New examples are welcome. Keep each one small and complete, read `SANDSCALE_API_KEY` from the
environment, stop every sandbox you start (in `finally`), add a `test.sh` that fails when the
example breaks, and write the README sections: what it shows, run, expected output.

## License

[MIT](LICENSE)
