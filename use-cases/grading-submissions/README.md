# Grading code submissions

Run every submission (from students, candidates, or model outputs in an evaluation) against
hidden tests, each in its own sandbox, so one submission cannot see another, read the tests'
answers off your disk, or take down the grader.

## What it shows

- One sandbox per submission, stopped after grading.
- A submission that tries `rm -rf /` only damages its own throwaway microVM; one that loops
  forever is cut off by the test's alarm and the command's `timeout`.
- Grading in parallel with a thread pool, bounded by your plan's concurrent sandbox limit.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
ada  8/8
bob  4/8
eve  4/8
max  error (Alarm clock)
```

(`eve`'s `rm -rf /` breaks only its own sandbox; what it scores depends on what was left of it.)
