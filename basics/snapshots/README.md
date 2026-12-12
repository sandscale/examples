# Snapshots

Prepare a sandbox once, snapshot its `/workspace`, and start new sandboxes from the snapshot
with everything already in place.

## What it shows

- `snapshot` archives a sandbox's `/workspace` (only that directory; nothing mounted into it, so
  no runtime secrets).
- `create({ snapshotId })` starts a new sandbox with the snapshot unpacked. The archive is
  checked before it is unpacked.
- Snapshots belong to the organization and count against its snapshot quota; delete them when
  you no longer need them.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
python3 main.py
go run ./go
```

## Expected output

```text
snapshot d52a6647-... is ready
prepared
hello snapshot
snapshot deleted
```
