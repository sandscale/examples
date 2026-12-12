"""An agent loop that fixes code by running its tests in a sandbox and reading the failures as data."""

import json
import os

import httpx
from sandscale import Sandscale

API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")
AUTH = {"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"}

PROJECT = {
    "go.mod": "module example.com/stats\n\ngo 1.22\n",
    "stats.go": (
        "package stats\n\nimport \"sort\"\n\n"
        "// Median returns the middle value of xs (the mean of the two middle values for an even count).\n"
        "func Median(xs []float64) float64 {\n"
        "\ts := append([]float64(nil), xs...)\n"
        "\tsort.Float64s(s)\n"
        "\treturn s[len(s)/2]\n"
        "}\n"
    ),
    "stats_test.go": (
        "package stats\n\nimport \"testing\"\n\n"
        "func TestMedianOdd(t *testing.T) {\n\tif got := Median([]float64{3, 1, 2}); got != 2 {\n\t\tt.Errorf(\"Median(3,1,2) = %v, want 2\", got)\n\t}\n}\n\n"
        "func TestMedianEven(t *testing.T) {\n\tif got := Median([]float64{4, 1, 3, 2}); got != 2.5 {\n\t\tt.Errorf(\"Median(4,1,3,2) = %v, want 2.5\", got)\n\t}\n}\n"
    ),
}

client = Sandscale()
box = client.sandboxes.create(template="builtin:go", timeout_seconds=900)


def run_tests() -> dict:
    """Runs go test -json in the sandbox and returns the counts and each failure with file, line and message."""
    client.sandboxes.run(box.id, "go test -json ./... > /workspace/report.json; true", workdir="/workspace", timeout=180, region=box.region)
    r = httpx.get(f"{API}/api/v1/sandbox/instances/{box.id}/test-results", params={"path": "/workspace/report.json"}, headers=AUTH, timeout=60)
    r.raise_for_status()
    res = r.json()
    return {k: res[k] for k in ("total", "passed", "failed")} | {
        "failures": [{k: f.get(k) for k in ("name", "file", "line", "message")} for f in res.get("failures", [])]
    }


def read_file(path: str) -> str:
    return client.sandboxes.read_text(box.id, f"/workspace/{path}", region=box.region)


def write_file(path: str, content: str) -> str:
    client.sandboxes.write_file(box.id, f"/workspace/{path}", content, region=box.region)
    return f"wrote {path}"


TOOLS = {
    "run_tests": (run_tests, {"type": "object", "properties": {}}),
    "read_file": (read_file, {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}),
    "write_file": (write_file, {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}),
}


def call(name: str, args: dict) -> str:
    out = TOOLS[name][0](**args)
    print(f"-> {name}({', '.join(args)}): {json.dumps(out)[:300] if not isinstance(out, str) else out[:120]!s}")
    return out if isinstance(out, str) else json.dumps(out)


def scripted_agent() -> None:
    """What a model does here, without a model: run, read the failure, fix, run again."""
    report = json.loads(call("run_tests", {}))
    assert report["failures"][0]["name"].endswith("TestMedianEven"), report
    source = call("read_file", {"path": "stats.go"})
    fixed = source.replace(
        "\treturn s[len(s)/2]\n",
        "\tif len(s)%2 == 0 {\n\t\treturn (s[len(s)/2-1] + s[len(s)/2]) / 2\n\t}\n\treturn s[len(s)/2]\n",
    )
    call("write_file", {"path": "stats.go", "content": fixed})


def claude_agent() -> None:
    import anthropic

    claude = anthropic.Anthropic()
    tools = [{"name": n, "description": f.__doc__ or n, "input_schema": s} for n, (f, s) in TOOLS.items()]
    messages = [{"role": "user", "content": "The Go tests in /workspace fail. Run them, fix the code (not the tests) and stop when they pass."}]
    for _ in range(10):
        reply = claude.messages.create(model=os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5"), max_tokens=2048, tools=tools, messages=messages)
        messages.append({"role": "assistant", "content": reply.content})
        calls = [b for b in reply.content if b.type == "tool_use"]
        if not calls:
            print("".join(b.text for b in reply.content if b.type == "text"))
            return
        messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": c.id, "content": call(c.name, c.input)} for c in calls]})


try:
    for path, content in PROJECT.items():
        client.sandboxes.write_file(box.id, f"/workspace/{path}", content, region=box.region)
    claude_agent() if os.environ.get("ANTHROPIC_API_KEY") else scripted_agent()
    final = run_tests()
    print(f"final: {final['passed']}/{final['total']} passed")
    assert final["failed"] == 0 and final["total"] == 2, final
finally:
    client.sandboxes.stop(box.id, region=box.region)
