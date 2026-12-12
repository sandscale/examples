import { Sandscale } from '@sandscale/sdk';

// Three approaches to the same task, each in its own sandbox, at the same time. Each sandbox is
// a separate microVM, so one experiment cannot see, slow down or break another.
const experiments = [
  { name: 'naive-recursion', code: 'def fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n' },
  { name: 'memoized', code: 'from functools import cache\n@cache\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n' },
  { name: 'iterative', code: 'def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n' },
];
const harness = 'import time\nfrom solution import fib\nt = time.perf_counter()\nassert fib(30) == 832040\nprint(f"{(time.perf_counter() - t) * 1000:.2f}")\n';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });

// When every sandbox your plan allows at once is in use, wait for one to free up instead of failing.
async function createWhenFree(name: string) {
  for (let attempt = 0; ; attempt++) {
    try {
      return await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 300, labels: { experiment: name } });
    } catch (e) {
      const err = e as { code?: string };
      if (err.code !== 'sandscale_limit_reached' || attempt >= 60) throw e;
      if (attempt === 0) console.log(`${name}: concurrent sandbox limit reached, waiting for a free slot`);
      await new Promise((r) => setTimeout(r, 3000));
    }
  }
}

async function runExperiment(e: (typeof experiments)[number]) {
  const box = await createWhenFree(e.name);
  try {
    await sandscale.sandboxes.writeFile(box.id, '/workspace/solution.py', e.code, { region: box.region });
    await sandscale.sandboxes.writeFile(box.id, '/workspace/bench.py', harness, { region: box.region });
    const run = await sandscale.sandboxes.run(box.id, 'python3 bench.py', { region: box.region, workdir: '/workspace', timeoutSeconds: 120 });
    return { name: e.name, ok: run.exitCode === 0, ms: Number(run.stdout.trim()), box: box.id };
  } finally {
    await sandscale.sandboxes.stop(box.id, { region: box.region });
  }
}

const results = await Promise.all(experiments.map(runExperiment));
results.sort((a, b) => a.ms - b.ms);
for (const r of results) console.log(`${r.name.padEnd(16)} ${r.ok ? `${r.ms.toFixed(2)} ms` : 'failed'}  (sandbox ${r.box.slice(0, 8)}, stopped)`);
console.log(`winner: ${results[0].name}`);
if (results.some((r) => !r.ok) || results[results.length - 1].name !== 'naive-recursion') throw new Error('unexpected results');
