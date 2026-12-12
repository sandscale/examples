"""Drive a headless Chromium with Playwright in a sandbox: fill a form, read the result, take a screenshot."""

import pathlib

from sandscale import Sandscale

PAGE = """<!doctype html>
<title>Signup</title>
<form id="f"><input name="email" placeholder="email"><button>Sign up</button></form>
<p id="out"></p>
<script>
document.getElementById("f").onsubmit = (e) => {
  e.preventDefault();
  const email = new FormData(e.target).get("email");
  document.getElementById("out").textContent = /^[^@]+@[^@]+$/.test(email) ? "Welcome, " + email : "Invalid email";
};
</script>
"""

SCRIPT = """
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page()
    page.goto("http://127.0.0.1:8000/index.html")
    for email in ["not-an-email", "ada@example.com"]:
        page.fill("input[name=email]", email)
        page.click("button")
        print(f"{email!r}: {page.text_content('#out')}")
    page.screenshot(path="/workspace/site/shot.png")
    browser.close()
"""

client = Sandscale()
# Chromium needs more than the default 512 MB: below 1 GB its renderer cannot start and pages never load.
box = client.sandboxes.create(template="builtin:browser", memory_mb=2048, cpu_count=2, timeout_seconds=600)
try:
    client.sandboxes.write_file(box.id, "/workspace/site/index.html", PAGE, region=box.region)
    client.sandboxes.write_file(box.id, "/workspace/check.py", SCRIPT, region=box.region)
    client.sandboxes.start_process(box.id, "python3 -m http.server 8000 --bind 127.0.0.1", workdir="/workspace/site", region=box.region)
    assert client.sandboxes.wait_for_port(box.id, 8000, region=box.region)

    run = client.sandboxes.run(box.id, "python3 check.py", workdir="/workspace", timeout=180, region=box.region)
    print(run.stdout.strip())
    assert run.exit_code == 0, run.stderr[-2000:]
    assert "Welcome, ada@example.com" in run.stdout and "Invalid email" in run.stdout

    png = client.sandboxes.download(box.id, "/workspace/site/shot.png", region=box.region)
    (pathlib.Path(__file__).resolve().parent / "shot.png").write_bytes(png)
    print(f"shot.png: {len(png)} bytes")
finally:
    client.sandboxes.stop(box.id, region=box.region)
