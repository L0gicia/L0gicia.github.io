"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");
const fixture = require("../tests/visual/stable-component-fixture");
const harnessFixture = require("../tests/visual/snapshot-fixture");

const baseURL = process.env.VISUAL_REFERENCE_URL || "https://l0gicia.github.io/";
const expectedSHA = process.env.VISUAL_REFERENCE_SHA;
const output = process.env.VISUAL_SNAPSHOT_DIR;
const states = [
  { width: 390, height: 1000, theme: "light", sidebar: "collapsed" },
  { width: 390, height: 1000, theme: "dark", sidebar: "collapsed" },
  { width: 1440, height: 1200, theme: "light", sidebar: "shown" },
  { width: 1440, height: 1200, theme: "dark", sidebar: "collapsed" }
];

async function main() {
  if (!output) throw new Error("Set VISUAL_SNAPSHOT_DIR to an ephemeral directory for same-commit component references");
  if (!expectedSHA || !/^[0-9a-f]{40}$/.test(expectedSHA)) throw new Error("Set VISUAL_REFERENCE_SHA to the exact deployed master commit");
  const outputDir = path.resolve(output);
  fs.rmSync(outputDir, { recursive: true, force: true });
  fs.mkdirSync(outputDir, { recursive: true });
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({ ignoreHTTPSErrors: true, deviceScaleFactor: 1 });
    await context.route("**/*", (route) => {
      const url = new URL(route.request().url());
      if (url.protocol.startsWith("http") && url.origin !== new URL(baseURL).origin) return route.abort();
      return route.continue();
    });
    const page = await context.newPage();
    await page.goto(baseURL, { waitUntil: "domcontentloaded" });
    const referenceAssetVersion = await page.locator('link[href*="/assets/css/main.css"]').evaluate((link) => {
      try { return new URL(link.href).searchParams.get("v"); } catch (_) { return null; }
    });
    if (referenceAssetVersion !== expectedSHA) {
      throw new Error(`Deployed CSS belongs to ${referenceAssetVersion || "an unknown commit"}, expected base commit ${expectedSHA}`);
    }
    for (const state of states) {
      await page.setViewportSize({ width: state.width, height: state.height });
      await page.setContent(fixture.html(baseURL, state), { waitUntil: "load" });
      await page.evaluate(() => document.fonts.ready);
      const fileName = `stable-components-${state.width}-${state.theme}-sidebar-${state.sidebar}--${process.platform}.png`;
      await page.locator("#stable-academic-components").screenshot({ path: path.join(outputDir, fileName), animations: "disabled" });
    }
    await page.setViewportSize({ width: 96, height: 80 });
    await page.setContent(harnessFixture.markup, { waitUntil: "load" });
    const parsedHarnessName = path.parse(harnessFixture.screenshotName);
    const harnessFileName = `${parsedHarnessName.name}--${process.platform}${parsedHarnessName.ext}`;
    await page.screenshot({ path: path.join(outputDir, harnessFileName), animations: "disabled" });
    const manifest = {
      source: baseURL,
      deployedCommit: referenceAssetVersion,
      capturedAt: new Date().toISOString(),
      browser: `Playwright Chromium ${browser.version()}`,
      componentSnapshotCount: states.length,
      harnessSnapshot: harnessFileName,
      scope: "Stable synthetic academic components with deployed CSS plus the standalone visual-test harness control; real-page text and record growth are validated separately.",
      note: "Ephemeral same-run reference tied to the exact protected-branch base commit. It is not an owner-approved personal visual baseline."
    };
    fs.writeFileSync(path.join(outputDir, "reference-manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`);
    console.log(`Captured ${states.length} stable component references from deployed commit ${referenceAssetVersion} using Playwright Chromium ${browser.version()}.`);
    await context.close();
  } finally {
    await browser.close();
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
