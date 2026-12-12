import asyncio
import json
import os

from autogen_core import CancellationToken
from autogen_core.tools import FunctionTool
from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=900)


async def run_python(code: str) -> str:
    """Runs Python 3 code in an isolated sandbox with no network and returns exit code, stdout and stderr."""

    def go() -> str:
        client.sandboxes.write_file(box.id, "/workspace/main.py", code, region=box.region)
        run = client.sandboxes.run(box.id, "python3 main.py", workdir="/workspace", timeout=120, region=box.region)
        return json.dumps({"exit_code": run.exit_code, "stdout": run.stdout[-4000:], "stderr": run.stderr[-2000:]})

    return await asyncio.to_thread(go)


run_python_tool = FunctionTool(run_python, description="Runs Python 3 code in an isolated Sandscale sandbox.")


async def main() -> None:
    try:
        if os.environ.get("OPENAI_API_KEY"):
            from autogen_agentchat.agents import AssistantAgent
            from autogen_ext.models.openai import OpenAIChatCompletionClient

            agent = AssistantAgent(
                "coder",
                model_client=OpenAIChatCompletionClient(model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")),
                tools=[run_python_tool],
                system_message="Compute answers by running Python with the run_python tool.",
                reflect_on_tool_use=True,
            )
            result = await agent.run(task="How many integers below one million are palindromes in both base 10 and base 2? Compute it.")
            print(f"agent: {result.messages[-1].content}")
        else:
            # No model key: run the same AutoGen tool the agent would call.
            code = "print(sum(int(str(n) == str(n)[::-1] and bin(n)[2:] == bin(n)[2:][::-1]) for n in range(1, 1_000_000)))\n"
            out = json.loads(await run_python_tool.run_json({"code": code}, CancellationToken()))
            print(f"run_python -> {out}")
            assert out["exit_code"] == 0 and out["stdout"].strip() == "19", out
            print("Set OPENAI_API_KEY to let the AutoGen agent write and run the code itself.")
    finally:
        client.sandboxes.stop(box.id, region=box.region)


asyncio.run(main())
