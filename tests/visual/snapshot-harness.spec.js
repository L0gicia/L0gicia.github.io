"use strict";

const { test, expect } = require("@playwright/test");
const { markup, screenshotName } = require("./snapshot-fixture");

test("candidate pixel baseline passes and an intentionally changed fixture is detected", async ({ page }) => {
  await page.setContent(markup);
  const baselineName = screenshotName;
  await expect(page).toHaveScreenshot(baselineName, { maxDiffPixelRatio: 0 });

  await page.locator("#candidate-surface").evaluate((surface) => surface.setAttribute("fill", "#b3244a"));
  await expect(page).not.toHaveScreenshot(baselineName, { maxDiffPixelRatio: 0 });
});
