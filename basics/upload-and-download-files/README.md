# Upload and download files

Put a project into a sandbox, run it, and bring the result back to your machine.

## What it shows

- `writeFile` / `upload` for text and binary files (parent directories are created).
- `listFiles` to see what is there.
- `readFile` / `download` to copy a generated file back, byte for byte.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
python3 main.py
go run ./go
```

## Expected output

```text
uploaded: blob.bin, data.csv, report.py
wrote out/summary.json
4d4b...  blob.bin
downloaded /tmp/sandscale-.../summary.json: { count: 3, mean: 84.66666666666667 }
blob.bin round trip: true
```

The Go version sorts a file inside the sandbox and prints `downloaded out.txt: apple, banana, cherry`.
