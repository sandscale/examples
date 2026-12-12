import { Sandscale } from '@sandscale/sdk';

// Batches are newer than @sandscale/sdk 1.0.0, so the batch route is called over REST here.
const API = process.env.SANDSCALE_BASE_URL ?? 'https://api.sandscale.dev';
async function api(method: string, path: string, body?: unknown) {
  const res = await fetch(API + path, {
    method,
    headers: { Authorization: `Bearer ${process.env.SANDSCALE_API_KEY}`, 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const json = res.status === 204 ? null : await res.json();
  if (!res.ok) throw new Error(`${method} ${path}: ${res.status} ${json?.error?.code}: ${json?.error?.message}`);
  return json;
}

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:python', cpuCount: 2, timeoutSeconds: 300 });

try {
  // Four test shards, each about two seconds long; one of them fails.
  for (const shard of [1, 2, 3, 4]) {
    const body = shard === 3 ? 'self.assertEqual(1 + 1, 3)' : 'self.assertTrue(True)';
    await sandscale.sandboxes.writeFile(
      box.id,
      `/workspace/tests/test_shard${shard}.py`,
      `import time, unittest\nclass T(unittest.TestCase):\n    def test_it(self):\n        time.sleep(2)\n        ${body}\n`,
    );
  }

  const started = Date.now();
  const batch = await api('POST', `/api/v1/sandbox/instances/${box.id}/exec/batch`, {
    commands: [1, 2, 3, 4].map((n) => ({
      name: `shard-${n}`,
      command: ['python3', '-m', 'unittest', '-q', `tests/test_shard${n}.py`],
    })),
    workdir: '/workspace',
    timeout_sec: 120,
  });
  const wall = (Date.now() - started) / 1000;

  for (const r of batch.results) {
    console.log(`shard ${r.index + 1}: exit ${r.exit_code} in ${r.duration_ms} ms${r.exit_code ? ` (${r.stderr.split('\n').find((l: string) => l.startsWith('AssertionError'))})` : ''}`);
  }
  console.log(`${batch.succeeded} passed, ${batch.failed} failed, ${batch.parallel} at a time, ${wall.toFixed(1)}s wall clock`);
  if (batch.total !== 4 || batch.succeeded !== 3 || batch.failed !== 1) throw new Error('unexpected batch result');
  if (wall > 7.5) throw new Error('shards did not run in parallel');
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
}
