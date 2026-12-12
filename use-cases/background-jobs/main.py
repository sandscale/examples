"""Start a long job in a sandbox, return at once, check on it later, and stop it."""

import time

from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=600)
try:
    job = ("python3 -u -c 'import time\n"
           "for i in range(1, 1000):\n"
           "    print(f\"processed batch {i}\")\n"
           "    time.sleep(1)'")
    proc = client.sandboxes.start_process(box.id, job, workdir="/workspace", region=box.region)
    print(f"started {proc.process_id} (pid {proc.pid}); the call returned at once")

    offset = 0
    for _ in range(3):
        time.sleep(3)
        logs = client.sandboxes.process_logs(box.id, proc.process_id, offset=offset, region=box.region)
        offset = logs.next_offset
        lines = logs.text.strip().splitlines()
        print(f"{logs.state}: {len(lines)} new lines, last: {lines[-1] if lines else '-'}")

    running = [p.process_id for p in client.sandboxes.list_processes(box.id, region=box.region) if p.state == "running"]
    print(f"running processes: {running}")
    assert proc.process_id in running

    print(f"stopped: {client.sandboxes.kill_process(box.id, proc.process_id, region=box.region)}")
    time.sleep(1)
    final = client.sandboxes.process_logs(box.id, proc.process_id, region=box.region)
    print(f"final state: {final.state}")
    assert final.state != "running" and offset > 0
finally:
    client.sandboxes.stop(box.id, region=box.region)
