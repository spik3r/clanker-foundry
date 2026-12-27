import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, mkdirSync, mkdtempSync, realpathSync, renameSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const tool = fileURLToPath(new URL("../scripts/verify-consumer-receipt.mjs", import.meta.url));
const files = ["revision.txt", "model.json", "foundry-manifest.json", "suite.json", "build.sha256", "acceptance.log"];
const sum = (content, file) => createHash("sha256").update(content).digest("hex") + "  " + file + "\n";

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), "consumer-receipt-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const observed = join(root, "observed");
  mkdirSync(observed);
  const expectedFile = join(root, "expected.sha256");
  const rows = files.map(file => sum(file, file));
  writeFileSync(expectedFile, rows.slice(0, -1).join(""));
  for (const file of files) writeFileSync(join(observed, file), file);
  const receipt = join(observed, "receipt.sha256");
  writeFileSync(receipt, rows.join(""));
  const run = (directory = observed, expected = expectedFile) =>
    spawnSync(process.execPath, [tool, expected, directory], { cwd: root, encoding: "utf8", timeout: 3000 });
  return { root, observed, expectedFile, receipt, rows, run };
}

test("verifier compares independently expected identity and refuses stale or altered evidence", (t) => {
  const { observed, receipt, rows, run } = fixture(t);
  assert.equal(run().status, 0);
  for (let i = 0; i < files.length - 1; i++) {
    const file = files[i];
    writeFileSync(receipt, rows.with(i, sum("older content", file)).join(""));
    const result = run();
    assert.equal(result.status, 1);
    assert.ok(result.stderr.includes("different from independently expected " + file));
  }
  writeFileSync(receipt, rows.slice(0, -1).join(""));
  assert.match(run().stderr, /missing or extra/);
  writeFileSync(receipt, rows.join(""));
  writeFileSync(join(observed, "acceptance.log"), "altered");
  assert.match(run().stderr, /recorded bytes differ for acceptance.log/);
});

test("verifier accepts a copy of the same self-contained receipt at a new path", (t) => {
  const { root, observed, run } = fixture(t);
  const moved = join(root, "relocated");
  cpSync(observed, moved, { recursive: true });
  rmSync(observed, { recursive: true });
  const result = run(moved);
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /verdict and provenance not verified/);
});

test("verifier reads the receipt selected by an interior symlink followed by ..", {
  skip: process.platform === "win32",
}, (t) => {
  const { root, observed, rows, run } = fixture(t);
  const review = join(root, "review");
  const work = join(review, "work");
  mkdirSync(work, { recursive: true });
  const stale = join(review, "observed");
  cpSync(observed, stale, { recursive: true });
  const oldModel = '{"version":"old"}';
  writeFileSync(join(stale, "model.json"), oldModel);
  writeFileSync(join(stale, "receipt.sha256"), rows.with(1, sum(oldModel, "model.json")).join(""));
  symlinkSync(work, join(root, "current"), "dir");
  symlinkSync(root, join(root, "alias"), "dir");

  // Keep .. literal so the filesystem traverses current first.
  const viaParent = "current/../observed";
  assert.equal(realpathSync.native(root + "/" + viaParent), realpathSync.native(stale));
  assert.notEqual(realpathSync.native(stale), realpathSync.native(observed));
  for (const directory of [observed, "./observed/", "alias/observed", "review/../observed"]) {
    const result = run(directory);
    assert.equal(result.status, 0, result.stderr);
  }
  for (const directory of [stale, viaParent, root + "/" + viaParent + "/."]) {
    const result = run(directory);
    assert.equal(result.status, 1, directory);
    assert.equal(result.stdout, "");
    assert.match(result.stderr, /different from independently expected model\.json/);
  }
});

test("verifier refuses a symlinked observed directory, including a trailing separator", {
  skip: process.platform === "win32",
}, (t) => {
  const { root, observed, run } = fixture(t);
  const linked = join(root, "linked-observed");
  symlinkSync(observed, linked, "dir");
  for (const directory of [linked, linked + "/", linked + "/.", linked + "/.//./"]) {
    const result = run(directory);
    assert.equal(result.status, 1, result.stderr);
    assert.match(result.stderr, /observed receipt root must be a directory, not a symlink/);
  }
});

test("verifier refuses linked observed files even when the external bytes match", {
  skip: process.platform === "win32",
}, (t) => {
  const { root, observed, run } = fixture(t);
  for (const file of ["receipt.sha256", ...files]) {
    const required = join(observed, file);
    const detached = join(root, file);
    renameSync(required, detached);
    symlinkSync(detached, required, "file");
    const result = run();
    assert.equal(result.status, 1, `must refuse symlinked ${file}`);
    assert.match(result.stderr, /not a regular observed receipt file/);
    assert.ok(result.stderr.includes(file));
    rmSync(required);
    renameSync(detached, required);
  }
});

test("verifier leaves the independently expected input path policy unchanged", {
  skip: process.platform === "win32",
}, (t) => {
  const { root, observed, expectedFile, run } = fixture(t);
  const linked = join(root, "linked-expected");
  symlinkSync(expectedFile, linked, "file");
  const result = run(observed, linked);
  assert.equal(result.status, 0, result.stderr);
});

test("verifier refuses an observed directory in place of a required file", (t) => {
  const { receipt, run } = fixture(t);
  rmSync(receipt);
  mkdirSync(receipt);
  const result = run();
  assert.equal(result.status, 1, result.stderr);
  assert.match(result.stderr, /not a regular observed receipt file: receipt\.sha256/);
});

test("verifier refuses an observed FIFO without waiting for a writer", {
  skip: process.platform === "win32",
}, (t) => {
  const { observed, run } = fixture(t);
  const log = join(observed, "acceptance.log");
  rmSync(log);
  const fifo = spawnSync("mkfifo", [log], { encoding: "utf8", timeout: 3000 });
  assert.ifError(fifo.error);
  assert.equal(fifo.status, 0, fifo.stderr);
  const result = run();
  assert.ifError(result.error);
  assert.equal(result.status, 1, result.stderr);
  assert.match(result.stderr, /not a regular observed receipt file: acceptance\.log/);
});
