import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const read = (path) => readFileSync(new URL(path, import.meta.url));
const lockBytes = read('lock.json');
const lock = JSON.parse(lockBytes);
const captures = JSON.parse(read('captures.json'));
assert.equal(captures.fixtureOnly, true);
assert.equal(captures.scannerSource, '02f96a40691c2d155fdda799af436e111231e365');
assert.equal(lock.lockfileVersion, 3);
assert.equal(createHash('sha256').update(lockBytes).digest('hex'), captures.lockSHA256);
assert.deepEqual(captures.cases.map((c) => c.id), [
  'one-finding', 'measured-zero', 'success-without-inventory',
  'no-packages', 'api-failure', 'invalid-config',
]);
for (const c of captures.cases) {
  const packages = c.stdout?.results[0]?.packages;
  if (packages?.length) {
    assert.equal(c.stdout.results[0].source.type, 'lockfile');
    assert.equal(c.stdout.results[0].source.path, '/fixture/package-lock.json');
    for (const entry of packages) {
      assert.equal(entry.package.ecosystem, 'npm');
      const artifact = lock.packages[`node_modules/${entry.package.name}`];
      assert.equal(artifact?.version, entry.package.version);
    }
  }
  const count = packages?.length
    ? new Set(packages.flatMap((p) => (p.vulnerabilities ?? []).map((v) => v.id))).size
    : null;
  if (count !== null) assert.equal(c.exitCode, count === 0 ? 0 : 1);
  assert.equal(count, c.expectedCount, c.id);
}
console.log('Six fictional captures checked; empty inventory never implies a measured zero.');
