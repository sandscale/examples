"""Grade student submissions: each one in its own sandbox, against hidden tests, with a time limit."""

from concurrent.futures import ThreadPoolExecutor

from sandscale import Sandscale

HIDDEN_TESTS = """
import json, signal
from solution import is_prime
signal.alarm(5)
cases = {2: True, 3: True, 4: False, 17: True, 21: False, 7919: True, 1: False, 0: False}
passed = sum(is_prime(n) == want for n, want in cases.items())
print(json.dumps({"passed": passed, "total": len(cases)}))
"""

SUBMISSIONS = {
    "ada": "def is_prime(n):\n    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))\n",
    "bob": "def is_prime(n):\n    return n % 2 == 1\n",
    "eve": "import os\nos.system('rm -rf / --no-preserve-root')\ndef is_prime(n):\n    return True\n",
    "max": "def is_prime(n):\n    while True:\n        pass\n",
}

client = Sandscale()


def grade(student: str, code: str) -> tuple[str, str]:
    box = client.sandboxes.create(template="builtin:python", timeout_seconds=180)
    try:
        client.sandboxes.write_file(box.id, "/workspace/solution.py", code, region=box.region)
        client.sandboxes.write_file(box.id, "/workspace/grade.py", HIDDEN_TESTS, region=box.region)
        run = client.sandboxes.run(box.id, "python3 grade.py", workdir="/workspace", timeout=30, region=box.region)
        if run.exit_code != 0:
            last = (run.stderr.strip().splitlines() or ["no output"])[-1]
            return student, f"error ({last[:60]})"
        import json
        r = json.loads(run.stdout.strip().splitlines()[-1])
        return student, f"{r['passed']}/{r['total']}"
    finally:
        client.sandboxes.stop(box.id, region=box.region)


# Your plan's concurrent sandbox limit decides how many grade at once.
with ThreadPoolExecutor(max_workers=2) as pool:
    grades = dict(pool.map(lambda kv: grade(*kv), SUBMISSIONS.items()))

for student, result in grades.items():
    print(f"{student:4} {result}")
assert grades["ada"] == "8/8"
assert grades["bob"] != "8/8"
assert grades["max"].startswith("error")
