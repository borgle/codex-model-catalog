import { readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const specPath = resolve(here, "../../spec/providers.json");
const outPath = resolve(here, "../src/providers.data.ts");

const spec = JSON.parse(readFileSync(specPath, "utf8"));
const content = `// Auto-generated from spec/providers.json by scripts/sync-spec.mjs. Do not edit manually.
export const BUILTIN_SPEC = ${JSON.stringify(spec, null, 2)} as const;
`;

writeFileSync(outPath, content, "utf8");
console.log(`Synced ${specPath} -> ${outPath}`);
