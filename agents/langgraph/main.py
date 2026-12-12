import json
import os

from langchain_core.tools import tool
from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:datascience", timeout_seconds=900)


@tool
def run_python(code: str) -> str:
    """Runs Python 3 code in an isolated sandbox (pandas, numpy, matplotlib; no network). Returns exit code, stdout and stderr."""
    client.sandboxes.write_file(box.id, "/workspace/cell.py", code, region=box.region)
    run = client.sandboxes.run(box.id, "python3 cell.py", workdir="/workspace", timeout=120, region=box.region)
    return json.dumps({"exit_code": run.exit_code, "stdout": run.stdout[-4000:], "stderr": run.stderr[-2000:]})


QUESTION = "Simulate 100,000 rolls of two dice with numpy (seed 7) and tell me how often the sum is 7, as a percentage with 2 decimals."

try:
    if os.environ.get("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        from langgraph.prebuilt import create_react_agent

        agent = create_react_agent(ChatOpenAI(model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")), [run_python])
        state = agent.invoke({"messages": [("user", QUESTION)]})
        for message in state["messages"]:
            if getattr(message, "tool_calls", None):
                print(f"tool call: {message.tool_calls[0]['args']['code'][:80]}...")
        print(f"agent: {state['messages'][-1].content}")
    else:
        # No model key: invoke the same LangChain tool the graph would call.
        code = (
            "import numpy as np\n"
            "rng = np.random.default_rng(7)\n"
            "rolls = rng.integers(1, 7, size=(100_000, 2)).sum(axis=1)\n"
            "print(f'{(rolls == 7).mean() * 100:.2f}')\n"
        )
        out = json.loads(run_python.invoke({"code": code}))
        print(f"run_python -> {out}")
        assert out["exit_code"] == 0 and 15.5 < float(out["stdout"]) < 17.8, out
        print("Set OPENAI_API_KEY to run the LangGraph ReAct agent.")
finally:
    client.sandboxes.stop(box.id, region=box.region)
