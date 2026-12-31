import { copyFileSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const specPath = resolve(here, "../../spec/providers.json");
const outPath = resolve(here, "../src/providers.data.ts");
const homepagePath = resolve(here, "../../spec/homepage.html");
const homepageDataPath = resolve(here, "../../spec/homepage-data.json");
const homepageOut = resolve(here, "../src/homepage.data.ts");
const licenseSrc = resolve(here, "../../LICENSE");
const licenseDest = resolve(here, "../LICENSE");

const spec = JSON.parse(readFileSync(specPath, "utf8"));
const content = `// Auto-generated from spec/providers.json by scripts/sync-spec.mjs. Do not edit manually.
export const BUILTIN_SPEC = ${JSON.stringify(spec, null, 2)} as const;
`;

writeFileSync(outPath, content, "utf8");
const homepage = readFileSync(homepagePath, "utf8");
const homepageData = JSON.parse(readFileSync(homepageDataPath, "utf8"));
const homepageContent = `// Auto-generated from spec/homepage.html and spec/homepage-data.json by scripts/sync-spec.mjs. Do not edit manually.
export const HOMEPAGE_TEMPLATE = ${JSON.stringify(homepage)};
export const HOMEPAGE_SITE_DATA = ${JSON.stringify(homepageData, null, 2)} as const;
`;
writeFileSync(homepageOut, homepageContent, "utf8");
copyFileSync(licenseSrc, licenseDest);
console.log(
  `Synced ${specPath} -> ${outPath}, ${homepagePath} + ${homepageDataPath} -> ${homepageOut}, and copied LICENSE`,
);
