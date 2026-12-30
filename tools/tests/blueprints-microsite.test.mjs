import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { join } from "node:path";
import test from "node:test";
import { outputRoot, pathExists, siteRoot } from "../scripts/shared.mjs";

const require = createRequire(import.meta.url);
const BLUEPRINT_SLUGS = [
  "fhir-to-dhis2-openfn",
  "non-fhir-to-fhir-analytics",
  "fhir-openmrs-facade",
  "federated-fhir-reference-resolution",
  "fhir-dhis2-direct-adaptor",
];

const DIAGRAM_FILES = [
  "hybrid-landscape.svg",
  "fhir-to-dhis2-openfn-arch.svg",
  "federated-fhir-reference-resolution-ingress.svg",
  "federated-fhir-reference-resolution-ops.svg",
  "fhir-openmrs-facade-arch.svg",
  "non-fhir-to-fhir-analytics-arch.svg",
  "fhir-dhis2-direct-adaptor-arch.svg",
];

test("static/blueprints ships compiled micro-site, covers, diagrams, and share pages", async () => {
  const staticBp = join(siteRoot, "static", "blueprints");
  assert.ok(await pathExists(join(staticBp, "index.html")), "static/blueprints/index.html missing");
  for (const slug of BLUEPRINT_SLUGS) {
    assert.ok(
      await pathExists(join(staticBp, "assets", "covers", `${slug}.svg`)),
      `missing cover SVG for ${slug}`,
    );
    assert.ok(
      await pathExists(join(staticBp, "b", slug, "index.html")),
      `missing share page for ${slug}`,
    );
  }
  for (const diag of DIAGRAM_FILES) {
    assert.ok(
      await pathExists(join(staticBp, "assets", "diagrams", diag)),
      `missing diagram SVG ${diag}`,
    );
  }
});

test("built ohs-docs site serves /blueprints/ and links to it across nav and docs", async () => {
  assert.ok(
    await pathExists(outputRoot),
    "Build output directory is missing; run `npm run check:build` first.",
  );

  const cfg = require(join(siteRoot, "docusaurus.config.js"));
  const expectedHref = `${cfg.baseUrl}blueprints/`;

  const [landingHtml, pathwaysHtml, samplesHtml, blueprintsHtml] = await Promise.all([
    readFile(join(outputRoot, "index.html"), "utf8"),
    readFile(join(outputRoot, "overview", "solutions-and-pathways", "index.html"), "utf8"),
    readFile(join(outputRoot, "overview", "architecture-samples", "index.html"), "utf8"),
    readFile(join(outputRoot, "blueprints", "index.html"), "utf8"),
  ]);

  assert.ok(
    landingHtml.includes(`href="${expectedHref}"`),
    `Landing page missing Blueprints link href="${expectedHref}"`,
  );
  assert.ok(
    pathwaysHtml.includes(`href="${expectedHref}"`),
    `GuideShell nav/sidebar missing Blueprints link href="${expectedHref}"`,
  );
  assert.ok(
    samplesHtml.includes(`href="${expectedHref}"`),
    `Architecture samples page missing Blueprints link href="${expectedHref}"`,
  );

  for (const id of ["BP-01", "BP-02", "BP-03", "BP-04", "BP-05"]) {
    assert.ok(blueprintsHtml.includes(id), `build/blueprints/index.html missing ${id}`);
  }
  assert.ok(
    blueprintsHtml.includes('href="../"'),
    "build/blueprints/index.html missing relative back-link href=\"../\" to OHS Docs",
  );
  assert.equal(
    blueprintsHtml.includes('href="/ohs-docs/"'),
    false,
    "build/blueprints/index.html must not hardcode /ohs-docs/",
  );
});
