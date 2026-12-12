# MCP: Sandscale in Claude Desktop, Cursor and Claude Code

Connect an MCP client to Sandscale's remote MCP server, `https://mcp.sandscale.dev/mcp`, and your
agent can start sandboxes, run commands, upload and download files and stop them, as you.

## What it shows

- The configuration for each client (files in this folder).
- `check.ts`, which walks the same discovery a client does before it signs you in: the 401 with
  `WWW-Authenticate: Bearer resource_metadata=...`, the protected resource metadata (RFC 9728),
  and the authorization server metadata (RFC 8414, PKCE S256, dynamic registration and client
  ID metadata documents). CI runs it every night.

Every client signs you in to Sandscale in your browser with OAuth. The agent gets a token bound
to the MCP server for your account and plan, never your password, and you can disconnect it at
any time (console: **Connect AI**, then **Connected agents**). Agents cannot change policies,
members, keys, sign-in, billing or webhooks; you do that in the console.

## Claude Code

```bash
claude mcp add --transport http sandscale https://mcp.sandscale.dev/mcp
```

Start Claude Code, run `/mcp`, choose `sandscale` and sign in in the browser. `--scope user` adds it
to every project; `--scope project` shares it through [`.mcp.json`](.mcp.json) (in this folder).

## Claude Desktop and claude.ai

Open **Customize**, then **Connectors**, choose **Add**, then **Add custom connector**. Paste
`https://mcp.sandscale.dev/mcp`, add it and sign in to Sandscale. On Team and Enterprise plans an
owner adds the connector under **Organization settings**, then each person connects.

## Cursor

Put [`cursor-mcp.json`](cursor-mcp.json) in `~/.cursor/mcp.json` (or `.cursor/mcp.json` of a project):

```json
{
  "mcpServers": {
    "sandscale": {
      "url": "https://mcp.sandscale.dev/mcp"
    }
  }
}
```

Open Cursor's MCP settings and choose **Connect** on `sandscale`.

## Try it

Ask your agent: *"Start a Sandscale sandbox, run `python3 -c 'import platform; print(platform.platform())'`
in it, then stop it."* It calls `sandscale_capabilities`, `sandbox_create`, `sandbox_run` and
`sandbox_stop`.

## Run the check

```bash
node check.ts
```

## Expected output

```text
POST /mcp without a token: 401, resource_metadata=https://mcp.sandscale.dev/.well-known/oauth-protected-resource/mcp
protected resource: https://mcp.sandscale.dev/mcp, authorization server https://auth.sandscale.dev, scopes mcp offline_access
authorization server: PKCE S256, registration https://auth.sandscale.dev/oauth2/mcp/register, client ID metadata documents: true
an MCP client can discover how to sign in
```
