#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
node index.ts
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
.venv/bin/python main.py
