import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "node:test";

const tool = fileURLToPath(new URL("../scripts/build-inventory.mjs", import.meta.url));
const invoke = (...args) => spawnSync(process.execPath, [tool, ...args], { encoding: "utf8" });
const snapshot = (root) => {
  const result = invoke(root);
  assert.equal(result.status, 0, result.stderr);
  return result.stdout;
};
function build(t) {
  const root = mkdtempSync(join(tmpdir(), "build-inventory-test-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(join(root, "a"));
  writeFileSync(join(root, "a/nested.txt"), "");
  writeFileSync(join(root, "a-1.txt"), "abc");
  return root;
}

test("inventory uses relative paths, pinned SHA-256 and global byte order", (t) => {
  const expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  a-1.txt\n"
    + "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  a/nested.txt\n";
  assert.equal(snapshot(build(t)), expected);
  assert.equal(snapshot(build(t)), expected);
});

test("a same-path byte change differs from independent expected build", (t) => {
  const expected = snapshot(build(t));
  const served = build(t);
  assert.equal(snapshot(served), expected);
  writeFileSync(join(served, "a-1.txt"), "abcd");
  assert.notEqual(snapshot(served), expected);
});

test("an unreferenced identical-byte file added after the first inventory changes the list", (t) => {
  const expected = snapshot(build(t));
  const served = build(t);
  assert.equal(snapshot(served), expected);
  writeFileSync(join(served, ".extra"), "abc");
  const after = snapshot(served);
  assert.notEqual(after, expected);
  assert.ok(after.includes("  .extra\n"));
  assert.equal(after.split("\n").filter((line) => !line.endsWith("  .extra")).join("\n"), expected);
});

test("unsupported path or symlink fails without partial inventory", (t) => {
  for (const [add, reason, refusedByFilesystem] of [
    [(root) => writeFileSync(join(root, "z space"), ""), /unsupported path component/],
    [(root) => writeFileSync(join(root, "z\n"), ""), /unsupported path component/],
    [(root) => writeFileSync(Buffer.concat([Buffer.from(root + "/z"), Buffer.from([0xff])]), ""), /unsupported path component/, "EILSEQ"],
    [(root) => symlinkSync("a-1.txt", join(root, "z-link")), /not a regular file/],
  ]) {
    const root = build(t);
    try {
      add(root);
    } catch (error) {
      // APFS cannot store an invalid UTF-8 name, so that case cannot exist there.
      if (!refusedByFilesystem || error.code !== refusedByFilesystem) throw error;
      t.diagnostic(`case not run: filesystem refused the invalid UTF-8 filename (${error.code})`);
      continue;
    }
    const result = invoke(root);
    assert.equal(result.status, 1);
    assert.equal(result.stdout, "");
    assert.match(result.stderr, reason);
  }
});

test("empty build or linked root fails without inventory", (t) => {
  const root = build(t);
  mkdirSync(join(root, "empty"));
  symlinkSync("empty", join(root, "linked"), "dir");
  for (const [name, reason] of [["empty", /no regular files/], ["linked", /root must be a directory/]]) {
    const result = invoke(join(root, name));
    assert.equal(result.status, 1);
    assert.equal(result.stdout, "");
    assert.match(result.stderr, reason);
  }
});
