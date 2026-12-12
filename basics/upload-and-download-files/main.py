import json
import pathlib
import tempfile

from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=300)
region = box.region

try:
    project = {
        "/workspace/project/data.csv": "name,score\nada,91\nlin,78\nsam,85\n",
        "/workspace/project/report.py": "\n".join(
            [
                "import csv, json",
                'rows = list(csv.DictReader(open("data.csv")))',
                'scores = [int(r["score"]) for r in rows]',
                'json.dump({"count": len(rows), "mean": sum(scores) / len(scores)}, open("out/summary.json", "w"))',
                'print("wrote out/summary.json")',
            ]
        ),
        "/workspace/project/blob.bin": bytes([0, 1, 2, 253, 254, 255]),
    }
    for path, data in project.items():
        client.sandboxes.upload(box.id, path, data, region=region)

    entries = client.sandboxes.list_files(box.id, "/workspace/project", region=region)
    print("uploaded:", ", ".join(sorted(e.path.split("/")[-1] for e in entries)))

    run = client.sandboxes.run(
        box.id, "mkdir -p out && python3 report.py && sha256sum blob.bin", workdir="/workspace/project", region=region
    )
    print(run.stdout.strip())

    local = pathlib.Path(tempfile.mkdtemp(prefix="sandscale-")) / "summary.json"
    local.write_bytes(client.sandboxes.download(box.id, "/workspace/project/out/summary.json", region=region))
    summary = json.loads(local.read_text())
    print(f"downloaded {local}: {summary}")

    blob = client.sandboxes.download(box.id, "/workspace/project/blob.bin", region=region)
    print(f"blob.bin round trip: {blob == project['/workspace/project/blob.bin']}")

    assert summary["count"] == 3 and round(summary["mean"]) == 85
    assert blob == bytes([0, 1, 2, 253, 254, 255])
finally:
    client.sandboxes.stop(box.id, region=region)
