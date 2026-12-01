import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { SCOPE, authUrl, pkce, setEnvLine } from '../bin/gmail-token.mjs';

test('pkce challenge is the S256 of the verifier', () => {
  const { verifier, challenge } = pkce();
  assert.equal(challenge, createHash('sha256').update(verifier).digest('base64url'));
  assert.ok(verifier.length >= 43);
});

test('auth URL asks for offline read-only access with PKCE and state', () => {
  const u = new URL(authUrl({ clientId: 'id', redirectUri: 'http://127.0.0.1:5', challenge: 'c', state: 's' }));
  assert.equal(u.searchParams.get('scope'), SCOPE);
  assert.equal(u.searchParams.get('access_type'), 'offline');
  assert.equal(u.searchParams.get('code_challenge_method'), 'S256');
  assert.equal(u.searchParams.get('state'), 's');
  assert.equal(u.searchParams.get('redirect_uri'), 'http://127.0.0.1:5');
});

test('setEnvLine replaces an existing key and keeps other lines', () => {
  const out = setEnvLine('A=1\nGMAIL_REFRESH_TOKEN=old\nB=2\n', 'GMAIL_REFRESH_TOKEN', '1//new-token');
  assert.equal(out, 'A=1\nGMAIL_REFRESH_TOKEN=1//new-token\nB=2\n');
});

test('setEnvLine appends to a file without a final newline, and to an empty one', () => {
  assert.equal(setEnvLine('A=1', 'K', 'v'), 'A=1\nK=v\n');
  assert.equal(setEnvLine('', 'K', 'v'), 'K=v\n');
});

test('setEnvLine refuses values that could break the file', () => {
  assert.throws(() => setEnvLine('', 'K', 'v\nEVIL=1'));
});

test('readClientJson reads a Desktop client file and rejects others', async () => {
  const { readClientJson } = await import('../bin/gmail-token.mjs');
  assert.deepEqual(readClientJson('{"installed":{"client_id":"a.apps.googleusercontent.com","client_secret":"GOCSPX-x"}}'),
    { clientId: 'a.apps.googleusercontent.com', clientSecret: 'GOCSPX-x' });
  assert.throws(() => readClientJson('{"foo":1}'));
});

test('setEnvLine leaves one line per key when the file has duplicates', () => {
  assert.equal(setEnvLine('K=a\nB=2\nK=\n', 'K', 'v'), 'K=v\nB=2\n');
});
