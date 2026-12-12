import Anthropic from '@anthropic-ai/sdk';
import { Sandscale } from '@sandscale/sdk';

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });
const box = await sandscale.sandboxes.create({ template: 'builtin:python', timeoutSeconds: 900 });

const tools = [
  {
    name: 'run_python',
    description: 'Runs Python 3 code in an isolated sandbox with no network and returns exit code, stdout and stderr.',
    input_schema: { type: 'object' as const, properties: { code: { type: 'string', description: 'The program to run.' } }, required: ['code'] },
  },
];

async function runTool(name: string, input: { code: string }): Promise<string> {
  if (name !== 'run_python') return `unknown tool ${name}`;
  await sandscale.sandboxes.writeFile(box.id, '/workspace/main.py', input.code, { region: box.region });
  const run = await sandscale.sandboxes.run(box.id, 'python3 main.py', { region: box.region, workdir: '/workspace', timeoutSeconds: 120 });
  return JSON.stringify({ exit_code: run.exitCode, stdout: run.stdout.slice(-4000), stderr: run.stderr.slice(-2000) });
}

const question = 'How many Sundays fell on the first of the month during the twentieth century (1901 to 2000)? Compute it.';

try {
  if (process.env.ANTHROPIC_API_KEY) {
    const anthropic = new Anthropic();
    const messages: Anthropic.MessageParam[] = [{ role: 'user', content: question }];
    for (let turn = 0; turn < 6; turn++) {
      const reply = await anthropic.messages.create({
        model: process.env.ANTHROPIC_MODEL ?? 'claude-sonnet-4-5',
        max_tokens: 1024,
        tools,
        messages,
      });
      messages.push({ role: 'assistant', content: reply.content });
      const calls = reply.content.filter((b) => b.type === 'tool_use');
      if (calls.length === 0) {
        console.log(reply.content.map((b) => (b.type === 'text' ? b.text : '')).join(''));
        break;
      }
      const results = [];
      for (const call of calls) {
        console.log(`tool ${call.name}:\n${(call.input as { code: string }).code}`);
        results.push({ type: 'tool_result' as const, tool_use_id: call.id, content: await runTool(call.name, call.input as { code: string }) });
      }
      messages.push({ role: 'user', content: results });
    }
  } else {
    // No model key: answer a tool_use block exactly as the loop above does.
    const code = 'import datetime\nprint(sum(datetime.date(y, m, 1).weekday() == 6 for y in range(1901, 2001) for m in range(1, 13)))\n';
    const result = JSON.parse(await runTool('run_python', { code }));
    console.log('tool_result for run_python:', result);
    if (result.exit_code !== 0 || result.stdout.trim() !== '171') throw new Error('unexpected tool result');
    console.log('Set ANTHROPIC_API_KEY to let Claude write and run the code itself.');
  }
} finally {
  await sandscale.sandboxes.stop(box.id, { region: box.region });
}
