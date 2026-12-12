"""Analyse a CSV with pandas and draw a chart in a sandbox, then bring the chart back."""

import pathlib
import random

from sandscale import Sandscale

random.seed(7)
rows = ["month,region,revenue"] + [
    f"2026-{m:02d},{r},{random.randint(80, 160) * (1.15 if r == 'eu' else 1) * (1 + m / 20):.0f}"
    for m in range(1, 13) for r in ("us", "eu", "apac")
]

ANALYSIS = """
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv("sales.csv")
pivot = df.pivot_table(index="month", columns="region", values="revenue", aggfunc="sum")
totals = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
print("revenue by region:")
print(totals.to_string())
print(f"best month: {df.groupby('month')['revenue'].sum().idxmax()}")

ax = pivot.plot(marker="o", figsize=(8, 4), title="Revenue by region, 2026")
ax.set_ylabel("revenue")
plt.tight_layout()
plt.savefig("chart.png", dpi=120)
"""

client = Sandscale()
box = client.sandboxes.create(template="builtin:datascience", timeout_seconds=600)
try:
    client.sandboxes.write_file(box.id, "/workspace/sales.csv", "\n".join(rows) + "\n", region=box.region)
    client.sandboxes.write_file(box.id, "/workspace/analysis.py", ANALYSIS, region=box.region)
    run = client.sandboxes.run(box.id, "python3 analysis.py", workdir="/workspace", timeout=180, region=box.region)
    print(run.stdout.strip())
    assert run.exit_code == 0, run.stderr

    png = client.sandboxes.download(box.id, "/workspace/chart.png", region=box.region)
    out = pathlib.Path(__file__).resolve().parent / "chart.png"
    out.write_bytes(png)
    print(f"chart.png: {len(png)} bytes, saved to {out.name}")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
finally:
    client.sandboxes.stop(box.id, region=box.region)
