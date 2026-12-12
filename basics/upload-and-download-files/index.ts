import { Sandscale } from '@sandscale/sdk';
import { mkdtemp, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 300 });
const region = box.region;

try {
  // Upload a small project: text files and a binary file.
  const project: Record<string, string | Uint8Array> = {
    '/workspace/project/data.csv': 'name,score\nada,91\nlin,78\nsam,85\n',
    '/workspace/project/report.py': [
      'import csv, json',
      'rows = list(csv.DictReader(open("data.csv")))',
      'scores = [int(r["score"]) for r in rows]',
      'json.dump({"count": len(rows), "mean": sum(scores) / len(scores)}, open("out/summary.json", "w"))',
      'print("wrote out/summary.json")',
    ].join('\n'),
    '/workspace/project/blob.bin': new Uint8Array([0, 1, 2, 253, 254, 255]),
  };
  for (const [path, data] of Object.entries(project)) {
    await sandscale.sandboxes.writeFile(box.id, path, data, { region });
  }

  const entries = await sandscale.sandboxes.listFiles(box.id, '/workspace/project', { region });
  console.log('uploaded:', entries.map((e) => e.path.split('/').pop()).sort().join(', '));

  const run = await sandscale.sandboxes.run(box.id, 'mkdir -p out && python3 report.py && sha256sum blob.bin', {
    region,
    workdir: '/workspace/project',
  });
  console.log(run.stdout.trim());

  // Download what the sandbox produced to a local file.
  const bytes = await sandscale.sandboxes.readFile(box.id, '/workspace/project/out/summary.json', { region });
  const local = join(await mkdtemp(join(tmpdir(), 'sandscale-')), 'summary.json');
  await writeFile(local, bytes);
  const summary = JSON.parse(await readFile(local, 'utf8'));
  console.log(`downloaded ${local}:`, summary);

  // Binary files come back byte for byte.
  const blob = await sandscale.sandboxes.readFile(box.id, '/workspace/project/blob.bin', { region });
  console.log(`blob.bin round trip: ${Buffer.from(blob).equals(Buffer.from(project['/workspace/project/blob.bin']))}`);

  if (summary.count !== 3 || Math.round(summary.mean) !== 85) throw new Error('unexpected summary');
  if (!Buffer.from(blob).equals(Buffer.from([0, 1, 2, 253, 254, 255]))) throw new Error('binary mismatch');
} finally {
  await sandscale.sandboxes.stop(box.id, { region });
}
