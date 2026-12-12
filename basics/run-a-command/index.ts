import { Sandscale } from '@sandscale/sdk';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:base', timeoutSeconds: 300 });
const region = box.region;

try {
  // A shell command line, with environment variables and a working directory.
  await sandscale.sandboxes.run(box.id, 'mkdir -p /workspace/app', { region });
  const env = await sandscale.sandboxes.run(box.id, 'echo "hello $NAME from $(pwd)"', {
    region,
    env: { NAME: 'sandscale' },
    workdir: '/workspace/app',
  });
  console.log(env.stdout.trim());

  // An argv list runs without a shell, so nothing in it is interpreted.
  const argv = await sandscale.sandboxes.run(box.id, ['printf', '%s\n', 'no $shell here'], { region });
  console.log(argv.stdout.trim());

  // Standard input.
  const stdin = await sandscale.sandboxes.run(box.id, 'wc -l', { region, stdin: 'one\ntwo\nthree\n' });
  console.log(`lines on stdin: ${stdin.stdout.trim()}`);

  // A failing command is a result, not an exception: read its exit code.
  const failed = await sandscale.sandboxes.run(box.id, 'echo oops >&2; exit 3', { region });
  console.log(`exit code ${failed.exitCode}, stderr: ${failed.stderr.trim()}`);

  // A command that runs longer than its timeout is ended.
  const slow = await sandscale.sandboxes.run(box.id, 'sleep 30', { region, timeoutSeconds: 2 });
  console.log(`timed out: ${slow.timedOut}`);

  if (env.stdout.trim() !== 'hello sandscale from /workspace/app') throw new Error('env or workdir');
  if (argv.stdout.trim() !== 'no $shell here') throw new Error('argv');
  if (stdin.stdout.trim() !== '3') throw new Error('stdin');
  if (failed.exitCode !== 3 || failed.stderr.trim() !== 'oops') throw new Error('exit code');
  if (!slow.timedOut) throw new Error('timeout');
} finally {
  await sandscale.sandboxes.stop(box.id, { region });
}
