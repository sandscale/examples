import { openai } from '@ai-sdk/openai';
import { Agent } from '@mastra/core/agent';
import { createTool } from '@mastra/core/tools';
import { Sandscale } from '@sandscale/sdk';
import { z } from 'zod';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 900 });

async function runPython(code: string) {
  await sandscale.sandboxes.writeFile(box.id, '/workspace/main.py', code, { region: box.region });
  const run = await sandscale.sandboxes.run(box.id, 'python3 main.py', { region: box.region, workdir: '/workspace', timeoutSeconds: 120 });
  return { exitCode: run.exitCode, stdout: run.stdout.slice(-4000), stderr: run.stderr.slice(-2000) };
}

const runPythonTool = createTool({
  id: 'run-python',
  description: 'Runs Python 3 code in an isolated sandbox with no network and returns exit code, stdout and stderr.',
  inputSchema: z.object({ code: z.string() }),
  outputSchema: z.object({ exitCode: z.number(), stdout: z.string(), stderr: z.string() }),
  execute: async ({ code }) => runPython(code),
});

const agent = new Agent({
  name: 'calculator',
  instructions: 'Compute answers by running Python with the run-python tool. Reply briefly.',
  model: openai(process.env.OPENAI_MODEL ?? 'gpt-4.1-mini'),
  tools: { runPythonTool },
});

try {
  if (process.env.OPENAI_API_KEY) {
    const result = await agent.generate('What is the 50th Fibonacci number (F1 = F2 = 1)? Compute it.');
    console.log(`agent: ${result.text}`);
  } else {
    // No model key: run the same Mastra tool the agent would call.
    const code = 'a, b = 1, 1\nfor _ in range(48):\n    a, b = b, a + b\nprint(b)\n';
    const result = (await runPythonTool.execute!({ code }, {})) as { stdout: string };
    console.log('run-python ->', result);
    if (result.stdout.trim() !== '12586269025') throw new Error('unexpected tool result');
    console.log('Set OPENAI_API_KEY to let the Mastra agent write and run the code itself.');
  }
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
}
