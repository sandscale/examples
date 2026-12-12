import json
import os

from crewai.tools import tool
from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:datascience", timeout_seconds=900)


@tool("Run Python")
def run_python(code: str) -> str:
    """Runs Python 3 code in an isolated sandbox (pandas and numpy, no network) and returns exit code, stdout and stderr."""
    client.sandboxes.write_file(box.id, "/workspace/cell.py", code, region=box.region)
    run = client.sandboxes.run(box.id, "python3 cell.py", workdir="/workspace", timeout=120, region=box.region)
    return json.dumps({"exit_code": run.exit_code, "stdout": run.stdout[-4000:], "stderr": run.stderr[-2000:]})


try:
    if os.environ.get("OPENAI_API_KEY"):
        from crewai import Agent, Crew, Task

        analyst = Agent(
            role="Data analyst",
            goal="Answer questions with numbers computed in Python",
            backstory="You never guess a number you can compute.",
            tools=[run_python],
            llm=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
        )
        task = Task(
            description="Build a pandas DataFrame of the integers 1 to 100 and report the mean of the ones divisible by 3 or 5.",
            expected_output="One number",
            agent=analyst,
        )
        print(f"crew: {Crew(agents=[analyst], tasks=[task]).kickoff()}")
    else:
        # No model key: run the same CrewAI tool the agent would call.
        code = "import pandas as pd\ns = pd.Series(range(1, 101))\nprint(s[(s % 3 == 0) | (s % 5 == 0)].mean())\n"
        out = json.loads(run_python.run(code=code))
        print(f"Run Python -> {out}")
        assert out["exit_code"] == 0 and out["stdout"].strip() == "51.4468085106383", out
        print("Set OPENAI_API_KEY to run the crew.")
finally:
    client.sandboxes.stop(box.id, region=box.region)
