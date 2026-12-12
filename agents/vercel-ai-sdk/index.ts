import { openai } from '@ai-sdk/openai';
import { Sandscale } from '@sandscale/sdk';
import { generateText, stepCountIs, tool } from 'ai';
import { z } from 'zod';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:node', timeoutSeconds: 900 });

const runJavaScript = tool({
  description: 'Runs a Node.js 22 script in an isolated sandbox with no network and returns exit code, stdout and stderr.',
  inputSchema: z.object({ code: z.string().describe('The script, an ES module.') }),
  execute: async ({ code }) => {
    await sandscale.sandboxes.writeFile(box.id, '/workspace/main.mjs', code, { region: box.region });
    const run = await sandscale.sandboxes.run(box.id, 'node main.mjs', { region: box.region, workdir: '/workspace', timeoutSeconds: 120 });
    return { exitCode: run.exitCode, stdout: run.stdout.slice(-4000), stderr: run.stderr.slice(-2000) };
  },
});

try {
  if (process.env.OPENAI_API_KEY) {
    const { text, steps } = await generateText({
      model: openai(process.env.OPENAI_MODEL ?? 'gpt-4.1-mini'),
      tools: { runJavaScript },
      stopWhen: stepCountIs(5),
      prompt: 'Compute the SHA-256 of the string "sandscale" in hex by running JavaScript. Reply with the hash only.',
    });
    console.log(`${steps.length} steps; answer: ${text}`);
  } else {
    // No model key: call the same tool through the AI SDK with the code a model would write.
    const code = "import { createHash } from 'node:crypto';\nconsole.log(createHash('sha256').update('sandscale').digest('hex'));\n";
    const result = await runJavaScript.execute!({ code }, { toolCallId: 'call_1', messages: [] });
    console.log('runJavaScript ->', result);
    const expected = (await import('node:crypto')).createHash('sha256').update('sandscale').digest('hex');
    if ((result as { stdout: string }).stdout.trim() !== expected) throw new Error('unexpected tool result');
    console.log('Set OPENAI_API_KEY to let the model write and run the code itself.');
  }
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
}
