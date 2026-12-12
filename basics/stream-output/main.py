import sys
import time

from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:base", timeout_seconds=300)

try:
    started = time.monotonic()
    arrivals = []

    def on_stdout(text: str) -> None:
        arrivals.append(time.monotonic() - started)
        sys.stdout.write(f"[{time.monotonic() - started:.1f}s] {text}")
        sys.stdout.flush()

    run = client.sandboxes.run(
        box.id,
        'for i in 1 2 3 4; do echo "step $i"; sleep 3; done; echo "warning: done" >&2',
        timeout=60,
        on_stdout=on_stdout,
        on_stderr=lambda text: sys.stdout.write(f"[stderr] {text}"),
        region=box.region,
    )
    print(f"exit code {run.exit_code}, streamed live: {run.streamed}")
    assert run.exit_code == 0 and "step 4" in run.stdout
    if run.streamed:
        assert len(arrivals) >= 3 and arrivals[-1] - arrivals[0] >= 4, "output did not arrive over time"
finally:
    client.sandboxes.stop(box.id, region=box.region)
