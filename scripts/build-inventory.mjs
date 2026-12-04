import { createHash } from "node:crypto";
import { createReadStream } from "node:fs";
import { lstat, readdir } from "node:fs/promises";
import { join, resolve } from "node:path";

async function collect(root, prefix, files) {
  for (const bytes of await readdir(join(root, prefix), { encoding: "buffer" })) {
    const name = bytes.toString("latin1");
    // Portable, unescaped sha256sum paths; reject raw bytes outside this grammar.
    if (!/^[A-Za-z0-9._-]+$/.test(name)) {
      throw new Error(`unsupported path component: ${JSON.stringify(name)}`);
    }
    const path = prefix ? `${prefix}/${name}` : name;
    const info = await lstat(join(root, path));
    if (info.isDirectory()) await collect(root, path, files);
    else if (info.isFile()) files.push(path);
    else throw new Error(`not a regular file or directory: ${path}`);
  }
}

try {
  if (process.argv.length !== 3) throw new Error("usage: node scripts/build-inventory.mjs DIRECTORY");
  const root = resolve(process.argv[2]);
  if (!(await lstat(root)).isDirectory()) throw new Error("inventory root must be a directory, not a symlink");
  const files = [];
  await collect(root, "", files);
  if (files.length === 0) throw new Error("inventory root contains no regular files");
  const lines = [];
  // Paths are ASCII, so default JS sort is equivalent to a global byte sort.
  for (const path of files.sort()) {
    const hash = createHash("sha256");
    for await (const chunk of createReadStream(join(root, path))) hash.update(chunk);
    lines.push(`${hash.digest("hex")}  ${path}\n`);
  }
  process.stdout.write(lines.join(""));
} catch (error) {
  console.error(`build-inventory: ${error.message}`);
  process.exitCode = 1;
}
