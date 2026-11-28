import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const tool = fileURLToPath(new URL("../scripts/verify-consumer-receipt.mjs", import.meta.url));
const files = ["revision.txt", "model.json", "foundry-manifest.json", "suite.json", "build.sha256", "acceptance.log"];
const sum = (content, file) => createHash("sha256").update(content).digest("hex") + "  " + file + "\n";

test("verifier compares independently expected identity and refuses stale or altered evidence", (t) => {
  const root = mkdtempSync(join(tmpdir(), "consumer-receipt-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const observed = join(root, "observed");
  mkdirSync(observed);
  const expectedFile = join(root, "expected.sha256");
  const rows = files.map(file => sum(file, file));
  writeFileSync(expectedFile, rows.slice(0, -1).join(""));
  for (const file of files) writeFileSync(join(observed, file), file);
  const receipt = join(observed, "receipt.sha256");
  const run = () => spawnSync(process.execPath, [tool, expectedFile, observed], { encoding: "utf8" });
  writeFileSync(receipt, rows.join(""));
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
