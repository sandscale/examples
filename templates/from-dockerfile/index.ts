import { Sandscale } from '@sandscale/sdk';

// Dockerfile builds are newer than @sandscale/sdk 1.0.0, so they are called over REST here.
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

const dockerfile = `FROM docker.io/library/python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
ARG GREETING=hello
RUN useradd -m agent && mkdir -p /opt/tools \\
 && printf '#!/bin/sh\\necho "%s from a Dockerfile template ($(python3 -V))"\\n' "$GREETING" > /opt/tools/greet \\
 && chmod +x /opt/tools/greet
ENV PATH=/opt/tools:$PATH
`;

const sandscale = new Sandscale({ apiKey: process.env.SANDSCALE_API_KEY });

// The builder reaches registries through your organization's egress allowlist: the `docker`
// preset covers Docker Hub. Turn it on for the build and put the policy back afterwards.
const policy = await sandscale.policy.get();
const presets = policy.egressPresets ?? [];
if (!presets.includes('docker')) await sandscale.policy.set({ egressPresets: [...presets, 'docker'] });

let templateId = '';
let boxId = '';
try {
  const created = await api('POST', '/api/v1/sandbox/templates', {
    name: `greeter-${Date.now()}`,
    dockerfile,
    build_args: { GREETING: 'howdy' },
  });
  const template = created.template ?? created;
  templateId = template.id;
  console.log(`template ${template.name} is ${template.status}`);

  // Follow the build: queued, building, exporting, verifying, succeeded.
  let last = '';
  for (let i = 0; i < 120; i++) {
    const st = await api('GET', `/api/v1/sandbox/templates/${template.id}/build-status`);
    if (st.build?.status !== last) console.log(`build ${(last = st.build?.status)}`);
    if (st.status === 'ready') break;
    if (st.status === 'failed') {
      const logs = await api('GET', `/api/v1/sandbox/templates/${template.id}/build-logs`);
      throw new Error(`build failed (${st.build?.failure_code}): ${String(logs.log).split('\n').slice(-8).join('\n')}`);
    }
    await new Promise((r) => setTimeout(r, 5000));
  }

  const box = await sandscale.sandboxes.create({ template: template.id, timeoutSeconds: 300 });
  boxId = box.id;
  const run = await sandscale.sandboxes.run(box.id, 'greet', { region: box.region });
  console.log(run.stdout.trim());
  if (!run.stdout.includes('howdy from a Dockerfile template (Python 3.13')) throw new Error('unexpected output');
} finally {
  if (boxId) await sandscale.sandboxes.stop(boxId);
  if (templateId) {
    await api('DELETE', `/api/v1/sandbox/templates/${templateId}`);
    console.log('template deleted');
  }
  if (!presets.includes('docker')) await sandscale.policy.set({ egressPresets: presets });
}
