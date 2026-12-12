import asyncio
import json
import os

from agents import Agent, Runner, function_tool
from agents.tool_context import ToolContext
from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:datascience", timeout_seconds=900)


@function_tool
def run_python(code: str) -> str:
    """Runs Python 3 code in an isolated sandbox (pandas and numpy installed, no network) and returns its output."""
    client.sandboxes.write_file(box.id, "/workspace/cell.py", code, region=box.region)
    run = client.sandboxes.run(box.id, "python3 cell.py", workdir="/workspace", timeout=120, region=box.region)
    return json.dumps({"exit_code": run.exit_code, "stdout": run.stdout[-4000:], "stderr": run.stderr[-2000:]})


agent = Agent(
    name="Analyst",
    instructions="Answer with numbers you computed by running Python with the run_python tool. Be brief.",
    model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
    tools=[run_python],
)
QUESTION = "What is the standard deviation of the first 1000 prime numbers? Round to 2 decimals."
CODE = (
    "import numpy as np\n"
    "primes, n = [], 2\n"
    "while len(primes) < 1000:\n"
    "    if all(n % p for p in primes if p * p <= n): primes.append(n)\n"
    "    n += 1\n"
    "print(round(float(np.std(primes)), 2))\n"
)


async def main() -> None:
    try:
        if os.environ.get("OPENAI_API_KEY"):
            result = await Runner.run(agent, QUESTION)
            print(f"agent: {result.final_output}")
        else:
            # No model key: call the same tool through the Agents SDK with the code a model would write.
            print(f"tool schema: {sorted(run_python.params_json_schema['properties'])}")
            ctx = ToolContext(context=None, tool_name=run_python.name, tool_call_id="call_1", tool_arguments=json.dumps({"code": CODE}))
            out = json.loads(await run_python.on_invoke_tool(ctx, json.dumps({"code": CODE})))
            print(f"run_python -> {out}")
            assert out["exit_code"] == 0 and out["stdout"].strip() == "2342.92", out
            print("Set OPENAI_API_KEY to let the agent write and run the code itself.")
    finally:
        client.sandboxes.stop(box.id, region=box.region)


asyncio.run(main())
