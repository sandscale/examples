# Data analysis with pandas and charts

The code interpreter pattern: give a sandbox some data and analysis code (often written by a
model), run it, and get back the numbers and the chart.

## What it shows

- `builtin:datascience`, which comes with pandas, NumPy, matplotlib and Jupyter, so there is
  nothing to install and the sandbox needs no network.
- Writing the data in, running the analysis, and downloading `chart.png` with `download`.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
revenue by region:
region
eu      ...
us      ...
apac    ...
best month: 2026-12
chart.png: 41234 bytes, saved to chart.png
```

The chart lands next to `main.py`.
