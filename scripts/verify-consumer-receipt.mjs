import { createHash } from "node:crypto";
import { lstatSync, readFileSync, realpathSync } from "node:fs";
import { join, resolve } from "node:path";

const facts = ["revision.txt", "model.json", "foundry-manifest.json", "suite.json", "build.sha256"];
const outputs = [...facts, "acceptance.log"];

function observedDirectory(path) {
  // On POSIX, resolve() would collapse .. before traversing an interior symlink.
  // Strip only terminal separators and dots so lstat still sees a final link.
  if (process.platform === "win32") {
    path = resolve(path);
  } else {
    while (path.length > 1 && (path.endsWith("/") || path.endsWith("/."))) {
      path = path.slice(0, path.endsWith("/") ? -1 : -2) || "/";
    }
  }
  if (!lstatSync(path).isDirectory()) throw new Error("observed receipt root must be a directory, not a symlink");
  return realpathSync.native(path);
}

function readObserved(root, name, encoding) {
  const path = join(root, name);
  if (!lstatSync(path).isFile()) throw new Error("not a regular observed receipt file: " + name);
  return readFileSync(path, encoding);
}

function parseSums(text, names) {
  if (!text.endsWith("\n")) throw new Error("missing final newline in checksum list");
  const rows = text.slice(0, -1).split("\n");
  if (rows.length !== names.length) throw new Error("missing or extra checksum entries");
  return rows.map((row, index) => {
    const match = /^([a-f0-9]{64})  ([a-z0-9.-]+)$/.exec(row);
    if (!match || match[2] !== names[index]) throw new Error("invalid checksum entry for " + names[index]);
    return match[1];
  });
}

try {
  const [expectedFile, observedDir] = process.argv.slice(2);
  if (process.argv.length !== 4) throw new Error("usage: verify-consumer-receipt.mjs EXPECTED.sha256 OBSERVED_DIR");
  const expected = parseSums(readFileSync(expectedFile, "utf8"), facts);
  const observedRoot = observedDirectory(observedDir);
  const recorded = parseSums(readObserved(observedRoot, "receipt.sha256", "utf8"), outputs);
  for (let i = 0; i < facts.length; i++) {
    if (expected[i] !== recorded[i]) throw new Error("different from independently expected " + facts[i]);
  }
  for (const [i, file] of outputs.entries()) {
    const bytes = readObserved(observedRoot, file);
    if (!bytes.length) throw new Error("empty recorded input " + file);
    const hash = createHash("sha256").update(bytes).digest("hex");
    if (hash !== recorded[i]) throw new Error("recorded bytes differ for " + file);
  }
  console.log("receipt bytes match the independent binding; verdict and provenance not verified");
} catch (err) {
  console.error("consumer receipt:", err.message);
  process.exitCode = 1;
}
