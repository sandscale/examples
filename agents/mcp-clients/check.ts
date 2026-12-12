// Walks the discovery an MCP client performs before it signs a person in. No credentials needed.
const MCP = process.env.SANDSCALE_MCP_URL ?? 'https://mcp.sandscale.dev/mcp';

const unauthenticated = await fetch(MCP, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' },
  body: JSON.stringify({
    jsonrpc: '2.0',
    id: 1,
    method: 'initialize',
    params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'sandscale-examples', version: '1.0.0' } },
  }),
});
const challenge = unauthenticated.headers.get('www-authenticate') ?? '';
const metadataUrl = /resource_metadata="([^"]+)"/.exec(challenge)?.[1];
console.log(`POST /mcp without a token: ${unauthenticated.status}, resource_metadata=${metadataUrl}`);
if (unauthenticated.status !== 401 || !metadataUrl) throw new Error('expected a 401 naming the resource metadata');

const resource = await (await fetch(metadataUrl)).json();
console.log(`protected resource: ${resource.resource}, authorization server ${resource.authorization_servers[0]}, scopes ${resource.scopes_supported.join(' ')}`);
if (resource.resource !== MCP) throw new Error('resource does not name the MCP endpoint');

const issuer = resource.authorization_servers[0];
const as = await (await fetch(`${issuer}/.well-known/oauth-authorization-server`)).json();
console.log(
  `authorization server: PKCE ${as.code_challenge_methods_supported.join(',')}, registration ${as.registration_endpoint}, client ID metadata documents: ${as.client_id_metadata_document_supported}`,
);
if (as.issuer !== issuer || !as.code_challenge_methods_supported.includes('S256') || !as.registration_endpoint) {
  throw new Error('authorization server metadata is incomplete');
}
console.log('an MCP client can discover how to sign in');
