import { readdirSync, readFileSync } from 'node:fs';
import { Sandscale } from '@sandscale/sdk';

const API = process.env.SANDSCALE_BASE_URL ?? 'https://api.sandscale.dev';
const projectDir = new URL('./project/', import.meta.url);

type TestResults = {
  total: number;
  passed: number;
  failed: number;
  failures: { name: string; file?: string; line?: number; message?: string }[];
};

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:go', timeoutSeconds: 600 });
try {
  for (const name of readdirSync(projectDir)) {
    await sandscale.sandboxes.writeFile(box.id, `/workspace/${name}`, readFileSync(new URL(name, projectDir), 'utf8'), { region: box.region });
  }
  const run = await sandscale.sandboxes.run(box.id, 'go test -json ./... > report.json', {
    region: box.region,
    workdir: '/workspace',
    timeoutSeconds: 180,
  });
  console.log(`go test exit code: ${run.exitCode}`);

  const res = await fetch(`${API}/api/v1/sandbox/instances/${box.id}/test-results?path=/workspace/report.json`, {
    headers: { Authorization: `Bearer ${process.env.SANDSCALE_API_KEY}` },
  });
  if (!res.ok) throw new Error(`test-results: ${res.status} ${await res.text()}`);
  const results = (await res.json()) as TestResults;
  console.log(`${results.passed}/${results.total} passed, ${results.failed} failed`);
  for (const f of results.failures) console.log(`  FAIL ${f.name} at ${f.file}:${f.line}: ${f.message?.trim()}`);

  const failed = results.failures.map((f) => f.name).sort();
  if (!failed.some((n) => n.includes('rounds_up')) || !failed.some((n) => n.includes('never_negative'))) {
    throw new Error(`unexpected failures: ${failed}`);
  }
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
}
