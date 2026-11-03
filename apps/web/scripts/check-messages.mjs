// Fails if a translation key exists in one language and not in another.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const dir = join(import.meta.dirname, "..", "messages");
const files = readdirSync(dir).filter((f) => f.endsWith(".json"));

function keys(obj, prefix = "") {
  return Object.entries(obj).flatMap(([k, v]) =>
    v && typeof v === "object" ? keys(v, `${prefix}${k}.`) : [`${prefix}${k}`],
  );
}

const byFile = Object.fromEntries(
  files.map((f) => [f, new Set(keys(JSON.parse(readFileSync(join(dir, f), "utf8"))))]),
);
const all = new Set(Object.values(byFile).flatMap((s) => [...s]));

let missing = 0;
for (const [file, set] of Object.entries(byFile)) {
  for (const key of all) {
    if (!set.has(key)) {
      console.error(`${file} is missing "${key}"`);
      missing++;
    }
  }
}

if (missing > 0) process.exit(1);
console.log(`OK: ${files.join(", ")} have the same ${all.size} keys.`);
