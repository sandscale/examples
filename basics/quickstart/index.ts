import { Sandscale } from '@sandscale/sdk';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });

const box = await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 300 });
console.log(`sandbox ${box.id} is ${box.status}`);
try {
  const run = await sandscale.sandboxes.run(box.id, 'python3 -c "print(6 * 7)"', { region: box.region });
  console.log(`stdout: ${run.stdout.trim()}`);
  console.log(`exit code: ${run.exitCode}`);
  if (run.exitCode !== 0 || run.stdout.trim() !== '42') throw new Error('unexpected result');
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
  console.log('stopped');
}
