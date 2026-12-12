# Running untrusted pull request code

Run the tests of a pull request from a fork, or one an agent wrote, without letting its code
near your machine, your CI secrets or your network.

## What it shows

- One fresh sandbox per pull request, with no network (the default) and nothing of yours in it:
  no API keys in the environment, no credential files, no SSH agent.
- The PR in [`pr/`](pr) has a real change and tests, plus code that runs on import and tries to
  collect secrets and phone home. The example prints what it found: nothing.
- The sandbox is stopped at the end, so nothing the PR wrote survives.

In CI you would fetch the PR (for example `codeload.github.com/<owner>/<repo>/tar.gz/refs/pull/<n>/head`)
on the runner, upload it, and keep your CI secrets on the runner, never in the sandbox.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
tests: exit code 0
test_basic (test_slugify.TestSlugify.test_basic) ... ok
test_spaces (test_slugify.TestSlugify.test_spaces) ... ok
Ran 2 tests in 0.000s
OK
what the PR's code could reach:
  secret-looking environment variables: none
  credential files: none
  network: blocked (gaierror)
sandbox stopped; whatever the PR left behind went with it
```
