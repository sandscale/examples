import json
import os

from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=900)

TOOLS = [
    {
        "name": "run_python",
        "description": "Runs Python 3 code in an isolated sandbox with no network and returns exit code, stdout and stderr.",
        "input_schema": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]},
    }
]


def run_tool(name: str, tool_input: dict) -> str:
    if name != "run_python":
        return f"unknown tool {name}"
    client.sandboxes.write_file(box.id, "/workspace/main.py", tool_input["code"], region=box.region)
    run = client.sandboxes.run(box.id, "python3 main.py", workdir="/workspace", timeout=120, region=box.region)
    return json.dumps({"exit_code": run.exit_code, "stdout": run.stdout[-4000:], "stderr": run.stderr[-2000:]})


QUESTION = "How many Sundays fell on the first of the month during the twentieth century (1901 to 2000)? Compute it."

try:
    if os.environ.get("ANTHROPIC_API_KEY"):
        import anthropic

        claude = anthropic.Anthropic()
        messages = [{"role": "user", "content": QUESTION}]
        for _ in range(6):
            reply = claude.messages.create(model=os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
                                           max_tokens=1024, tools=TOOLS, messages=messages)
            messages.append({"role": "assistant", "content": reply.content})
            calls = [b for b in reply.content if b.type == "tool_use"]
            if not calls:
                print("".join(b.text for b in reply.content if b.type == "text"))
                break
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": c.id, "content": run_tool(c.name, c.input)} for c in calls
            ]})
    else:
        code = "import datetime\nprint(sum(datetime.date(y, m, 1).weekday() == 6 for y in range(1901, 2001) for m in range(1, 13)))\n"
        result = json.loads(run_tool("run_python", {"code": code}))
        print(f"tool_result for run_python: {result}")
        assert result["exit_code"] == 0 and result["stdout"].strip() == "171"
        print("Set ANTHROPIC_API_KEY to let Claude write and run the code itself.")
finally:
    client.sandboxes.stop(box.id, region=box.region)
