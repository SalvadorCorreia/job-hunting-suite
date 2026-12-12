#!/usr/bin/env node
// Get a Gmail refresh token for career-ops' gmail plugin (and linkedin-alerts),
// and save it as GMAIL_REFRESH_TOKEN in <data root>/.env.
//
// Usage: CAREER_OPS_ROOT=<data folder> bin/gmail-token [client_secret_....json]
//   With the client JSON Google lets you download, its ID and secret go into .env first;
//   without it, GMAIL_CLIENT_ID / GMAIL_CLIENT_SECRET must already be in .env.
//
// It runs Google's OAuth flow for a "Desktop app" client on your own machine: a
// one-off listener on 127.0.0.1, PKCE, a state check, and the read-only Gmail
// scope. The token is written to .env (mode 600) and never printed.
// Setup steps: docs/mail.md.

import { createHash, randomBytes } from 'node:crypto';
import { chmodSync, existsSync, readFileSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { join } from 'node:path';
import { parseEnv } from 'node:util';
import { fileURLToPath } from 'node:url';

export const SCOPE = 'https://www.googleapis.com/auth/gmail.readonly';
const AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth';
const TOKEN_URL = 'https://oauth2.googleapis.com/token';

export function pkce() {
  const verifier = randomBytes(48).toString('base64url');
  const challenge = createHash('sha256').update(verifier).digest('base64url');
  return { verifier, challenge };
}

export function authUrl({ clientId, redirectUri, challenge, state }) {
  const p = new URLSearchParams({
    client_id: clientId, redirect_uri: redirectUri, response_type: 'code', scope: SCOPE,
    access_type: 'offline', prompt: 'consent', code_challenge: challenge,
    code_challenge_method: 'S256', state,
  });
  return `${AUTH_URL}?${p}`;
}

/** Return .env text with KEY=value set: the existing line replaced, or one appended. */
export function setEnvLine(text, key, value) {
  if (!/^[A-Za-z0-9._~+/=-]+$/.test(value)) throw new Error(`${key}: unexpected characters in value`);
  const line = `${key}=${value}`;
  // Every existing line for the key goes; the new one takes the first one's place.
  const re = new RegExp(`^\\s*(export\\s+)?${key}\\s*=.*$`);
  const lines = text ? text.replace(/\n$/, '').split('\n') : [];
  const at = lines.findIndex(l => re.test(l));
  if (at === -1) return [...lines, line].join('\n') + '\n';
  return lines.map((l, i) => (i === at ? line : l)).filter((l, i) => i === at || !re.test(l)).join('\n') + '\n';
}

/** Client ID and secret from Google's downloaded client JSON ({"installed": {...}}). */
export function readClientJson(text) {
  const data = JSON.parse(text);
  const c = data.installed || data.web || {};
  if (!c.client_id || !c.client_secret) throw new Error('not a Google OAuth client file (no installed.client_id / client_secret)');
  return { clientId: c.client_id, clientSecret: c.client_secret };
}

async function main() {
  const root = process.env.CAREER_OPS_ROOT;
  if (!root || !existsSync(root)) {
    console.error('Set CAREER_OPS_ROOT to your career-ops data folder first.');
    process.exit(2);
  }
  const envPath = join(root, '.env');
  const jsonPath = process.argv[2];
  if (jsonPath) {
    // The client JSON Google offers to download when it creates a Desktop client.
    const client = readClientJson(readFileSync(jsonPath, 'utf8'));
    let t = existsSync(envPath) ? readFileSync(envPath, 'utf8') : '';
    t = setEnvLine(t, 'GMAIL_CLIENT_ID', client.clientId);
    t = setEnvLine(t, 'GMAIL_CLIENT_SECRET', client.clientSecret);
    writeFileSync(envPath, t, { mode: 0o600 });
    chmodSync(envPath, 0o600);
    console.log(`Saved the client ID and secret from ${jsonPath} in ${envPath}. You can delete that file now.`);
  }
  const text = existsSync(envPath) ? readFileSync(envPath, 'utf8') : '';
  const env = parseEnv(text.endsWith('\n') || !text ? text : `${text}\n`);
  const clientId = env.GMAIL_CLIENT_ID, clientSecret = env.GMAIL_CLIENT_SECRET;
  if (!clientId || !clientSecret) {
    console.error(`Put GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET in ${envPath} first (docs/mail.md).`);
    process.exit(2);
  }
  const { verifier, challenge } = pkce();
  const state = randomBytes(16).toString('hex');

  const server = createServer();
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const redirectUri = `http://127.0.0.1:${server.address().port}`;
  console.log('Open this link in a browser signed in to the mailbox the agent reads:\n');
  console.log(authUrl({ clientId, redirectUri, challenge, state }));
  console.log('\nWaiting for Google to send you back here (Ctrl-C to stop)...');

  const code = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('timed out after 10 minutes')), 600_000);
    server.on('request', (req, res) => {
      const u = new URL(req.url, redirectUri);
      if (u.pathname !== '/') { res.writeHead(404).end(); return; }
      const ok = u.searchParams.get('state') === state && u.searchParams.get('code');
      res.writeHead(ok ? 200 : 400, { 'Content-Type': 'text/plain; charset=utf-8' })
        .end(ok ? 'Done. You can close this tab.' : 'Something went wrong; see the terminal.');
      clearTimeout(timer);
      if (ok) resolve(u.searchParams.get('code'));
      else reject(new Error(u.searchParams.get('error') || 'state mismatch or no code'));
    });
  }).finally(() => server.close());

  const res = await fetch(TOKEN_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      code, client_id: clientId, client_secret: clientSecret, redirect_uri: redirectUri,
      grant_type: 'authorization_code', code_verifier: verifier,
    }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.refresh_token) {
    console.error(`Token exchange failed: ${res.status} ${data.error || ''} ${data.error_description || ''}`.trim());
    process.exit(1);
  }
  const current = existsSync(envPath) ? readFileSync(envPath, 'utf8') : '';
  writeFileSync(envPath, setEnvLine(current, 'GMAIL_REFRESH_TOKEN', data.refresh_token), { mode: 0o600 });
  chmodSync(envPath, 0o600);
  console.log(`Saved GMAIL_REFRESH_TOKEN in ${envPath}.`);
  console.log('Check it: node plugins.mjs run job-alerts --dry-run (in the career-ops folder)');
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  main().catch(err => { console.error(`gmail-token: ${err.message}`); process.exit(1); });
}
