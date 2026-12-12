import { Sandscale } from '@sandscale/sdk';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });

// 1. Prepare a sandbox once: here a small "dependency" and a config file under /workspace.
const base = await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 300 });
let snapshotId = '';
try {
  await sandscale.sandboxes.run(
    base.id,
    'mkdir -p /workspace/lib && printf "def greet(n):\\n    return f\\"hello {n}\\"\\n" > /workspace/lib/greeting.py && echo prepared > /workspace/state.txt',
    { region: base.region },
  );
  // 2. Snapshot /workspace.
  const snap = await sandscale.sandboxes.snapshot(base.id, { label: 'prepared-workspace', region: base.region });
  snapshotId = snap.id;
  console.log(`snapshot ${snap.id} is ${snap.status}`);
} finally {
  await sandscale.sandboxes.stop(base.id, { region: base.region });
}

// 3. Start a new sandbox from the snapshot: the prepared files are already there.
const restored = await sandscale.sandboxes.create({ snapshotId, timeoutSeconds: 300 });
try {
  const run = await sandscale.sandboxes.run(
    restored.id,
    'cat /workspace/state.txt && cd /workspace/lib && python3 -c "from greeting import greet; print(greet(\'snapshot\'))"',
    { region: restored.region },
  );
  console.log(run.stdout.trim());
  if (!run.stdout.includes('prepared') || !run.stdout.includes('hello snapshot')) throw new Error('snapshot not restored');
} finally {
  await sandscale.sandboxes.stop(restored.id, { region: restored.region });
  await sandscale.snapshots.delete(snapshotId);
  console.log('snapshot deleted');
}
