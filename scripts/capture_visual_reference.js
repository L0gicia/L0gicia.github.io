"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");
const { candidates, screenshotName, selectState } = require("../tests/visual/site-candidates");
const fixture = require("../tests/visual/snapshot-fixture");

const baseURL = process.env.VISUAL_REFERENCE_URL || "https://l0gicia.github.io/";
const output = process.env.VISUAL_SNAPSHOT_DIR;

async function main() {
  if (!output) throw new Error("Set VISUAL_SNAPSHOT_DIR to an ephemeral directory for same-run reference screenshots");
  const outputDir = path.resolve(output);
  fs.rmSync(outputDir, { recursive: true, force: true });
  fs.mkdirSync(outputDir, { recursive: true });
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({ ignoreHTTPSErrors: true });
    await context.route("**/*", (route) => {
      const url = new URL(route.request().url());
      if (url.protocol.startsWith("http") && url.origin !== new URL(baseURL).origin) return route.abort();
      return route.continue();
    });
    const page = await context.newPage();
    let total = 0;
    let referenceAssetVersion = null;
    for (const candidate of candidates) {
      for (const theme of candidate.themes) {
        for (const sidebarCollapsed of candidate.sidebars) {
          await selectState(page, baseURL, candidate, theme, sidebarCollapsed);
          if (referenceAssetVersion === null) {
            referenceAssetVersion = await page.locator('link[href*="/assets/css/main.css"]').evaluate((link) => {
              try { return new URL(link.href).searchParams.get("v"); } catch (_) { return null; }
            });
          }
          const fileName = `${screenshotName(candidate, theme, sidebarCollapsed).replace(/\.png$/, "")}--${process.platform}.png`;
          await page.screenshot({ path: path.join(outputDir, fileName), fullPage: true, animations: "disabled" });
          total += 1;
        }
      }
    }
    await page.setViewportSize({ width: 96, height: 80 });
    await page.setContent(fixture.markup);
    const fixtureName = `${fixture.screenshotName.replace(/\.png$/, "")}--${process.platform}.png`;
    await page.screenshot({ path: path.join(outputDir, fixtureName), fullPage: true, animations: "disabled" });
    const manifest = {
      source: baseURL,
      deployedAssetVersion: referenceAssetVersion,
      capturedAt: new Date().toISOString(),
      browser: `Playwright Chromium ${browser.version()}`,
      snapshotCount: total,
      note: "Ephemeral same-run comparison reference from the deployed master site. Not an approved baseline; third-party requests are blocked."
    };
    fs.writeFileSync(path.join(outputDir, "reference-manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`);
    console.log(`Captured ${total} deployed-master reference screenshots using Playwright Chromium ${browser.version()}; deployed CSS asset version ${referenceAssetVersion || "not encoded"}.`);
    await context.close();
  } finally {
    await browser.close();
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
