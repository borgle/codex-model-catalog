import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, "../../..");
const specPath = resolve(repoRoot, "spec/providers.json");
const homepagePath = resolve(repoRoot, "web/homepage.html");
const homepageDataPath = resolve(repoRoot, "web/homepage-data.json");
const generatedDir = resolve(here, "../src/generated");
const outPath = resolve(generatedDir, "providers.data.ts");
const homepageOut = resolve(generatedDir, "homepage.data.ts");
const licenseSrc = resolve(repoRoot, "LICENSE");
const licenseDest = resolve(here, "../LICENSE");

mkdirSync(generatedDir, { recursive: true });

const spec = JSON.parse(readFileSync(specPath, "utf8"));
const content = `// Auto-generated from spec/providers.json by scripts/sync-spec.mjs. Do not edit manually.
export const BUILTIN_SPEC = ${JSON.stringify(spec, null, 2)} as const;
`;
writeFileSync(outPath, content, "utf8");

const homepage = readFileSync(homepagePath, "utf8");
const homepageData = JSON.parse(readFileSync(homepageDataPath, "utf8"));
const homepageContent = `// Auto-generated from web/homepage.html and web/homepage-data.json by scripts/sync-spec.mjs. Do not edit manually.
export const HOMEPAGE_TEMPLATE = ${JSON.stringify(homepage)};
export const HOMEPAGE_SITE_DATA = ${JSON.stringify(homepageData, null, 2)} as const;
`;
writeFileSync(homepageOut, homepageContent, "utf8");

copyFileSync(licenseSrc, licenseDest);
console.log(
  `Synced ${specPath} -> ${outPath}, ${homepagePath} + ${homepageDataPath} -> ${homepageOut}, and copied LICENSE`,
);
