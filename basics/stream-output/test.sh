#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
node index.ts
python3 main.py
go run ./go
