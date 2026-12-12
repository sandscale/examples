import { Sandscale } from '@sandscale/sdk';

// Fork is newer than @sandscale/sdk 1.0.0, so it is called over the REST API here.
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
const parent = await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 300 });
const children: string[] = [];

try {
  // Expensive setup done once: files on disk and a process with state in memory.
  await sandscale.sandboxes.run(parent.id, 'echo "def solve(x): return x" > /workspace/solution.py', { region: parent.region });
  await sandscale.sandboxes.run(
    parent.id,
    'nohup python3 -c "import time\nn=0\nwhile True:\n  n+=1\n  open(\'/workspace/ticks\',\'w\').write(str(n))\n  time.sleep(0.2)" >/dev/null 2>&1 &',
    { region: parent.region },
  );
  await new Promise((r) => setTimeout(r, 1000));

  // Fork into two copies: memory and disk, from one snapshot.
  const fork = await api('POST', `/api/v1/sandbox/instances/${parent.id}/fork`, { count: 2 });
  for (const c of fork.children) if (c.id) children.push(c.id);
  console.log(`forked ${fork.started} of ${fork.requested} children; parent paused ${fork.parent_stopped_ms} ms`);

  // Each child tries a different approach on its own copy.
  const approaches = ['def solve(x): return x * 2', 'def solve(x): return x + x'];
  const results = await Promise.all(
    children.map(async (id, i) => {
      await sandscale.sandboxes.writeFile(id, '/workspace/solution.py', approaches[i]);
      const run = await sandscale.sandboxes.run(
        id,
        'sleep 1; python3 -c "from solution import solve; print(solve(21))"; pgrep -f "while True" >/dev/null && echo "counter still running at $(cat ticks)"',
        { workdir: '/workspace' },
      );
      return { id, approach: approaches[i], stdout: run.stdout.trim().split('\n') };
    }),
  );
  for (const r of results) console.log(`${r.id.slice(0, 8)} ${r.approach} -> ${r.stdout.join(' | ')}`);

  const parentRun = await sandscale.sandboxes.run(parent.id, 'python3 -c "from solution import solve; print(solve(21))"', {
    region: parent.region,
    workdir: '/workspace',
  });
  console.log(`parent unchanged -> ${parentRun.stdout.trim()}`);

  if (results.some((r) => r.stdout[0] !== '42' || !r.stdout[1]?.startsWith('counter still running'))) throw new Error('fork');
  if (parentRun.stdout.trim() !== '21') throw new Error('parent changed');
} finally {
  for (const id of children) await sandscale.sandboxes.stop(id).catch((e) => console.error(e));
  await sandscale.sandboxes.stop(parent.id, { region: parent.region });
}
