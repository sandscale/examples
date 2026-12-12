import { Sandscale } from '@sandscale/sdk';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:base', timeoutSeconds: 300 });

try {
  const started = Date.now();
  const arrivals: number[] = [];
  const run = await sandscale.sandboxes.run(
    box.id,
    'for i in 1 2 3 4; do echo "step $i"; sleep 3; done; echo "warning: done" >&2',
    {
      region: box.region,
      timeoutSeconds: 60,
      onStdout: (text) => {
        arrivals.push(Date.now() - started);
        process.stdout.write(`[${((Date.now() - started) / 1000).toFixed(1)}s] ${text}`);
      },
      onStderr: (text) => process.stdout.write(`[stderr] ${text}`),
    },
  );
  console.log(`exit code ${run.exitCode}, streamed live: ${run.streamed}`);
  if (run.exitCode !== 0 || !run.stdout.includes('step 4')) throw new Error('unexpected output');
  // Live output arrives while the command runs, not all at once at the end.
  if (run.streamed && (arrivals.length < 3 || arrivals[arrivals.length - 1] - arrivals[0] < 4000)) {
    throw new Error('output did not arrive over time');
  }
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
}
