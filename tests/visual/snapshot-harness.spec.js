"use strict";

const { test, expect } = require("@playwright/test");

const candidateFixture = `<!doctype html><html><head><style>
html, body { width: 96px; height: 80px; margin: 0; overflow: hidden; background: #f6f7f7; }
svg { display: block; width: 96px; height: 80px; }
</style></head><body><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 80" aria-label="Visual comparison harness fixture">
<rect width="96" height="80" fill="#f6f7f7"/><rect id="candidate-surface" x="8" y="8" width="80" height="64" rx="4" fill="#dcefeb"/><path d="M16 48h64" stroke="#087f70" stroke-width="2"/>
</svg></body></html>`;

test("candidate pixel baseline passes and an intentionally changed fixture is detected", async ({ page }) => {
  await page.setContent(candidateFixture);
  const baselineName = "candidate-visual-fixture.png";
  await expect(page).toHaveScreenshot(baselineName, { maxDiffPixelRatio: 0 });

  await page.locator("#candidate-surface").evaluate((surface) => surface.setAttribute("fill", "#b3244a"));
  await expect(page).not.toHaveScreenshot(baselineName, { maxDiffPixelRatio: 0 });
});
