import assert from 'node:assert/strict';
import { access, readFile } from 'node:fs/promises';
import { test } from 'node:test';

const output = new URL('../dist-release/', import.meta.url);

await test('public release contains the compiled game and its level', async () => {
  const index = await readFile(new URL('index.html', output), 'utf8');
  const entry = index.match(/<script\b[^>]*\bsrc="\/(assets\/[^"/]+\.js)"/);
  assert.ok(entry, 'index.html must reference the compiled game entry');
  await access(new URL(entry[1], output));
  const level = JSON.parse(await readFile(new URL('level.json', output), 'utf8'));
  assert.equal(level.name, 'Iron Valley');
});

await test('public release does not include the local level editor', async () => {
  await assert.rejects(access(new URL('editor.html', output)), { code: 'ENOENT' });
});
