"use strict";

const { test, expect } = require("@playwright/test");
const { candidates, screenshotName, selectState } = require("./site-candidates");

test("representative site candidate screenshots match the pinned technical baselines", async ({ page, context }) => {
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol.startsWith("http") && url.origin !== new URL(test.info().project.use.baseURL).origin) return route.abort();
    return route.continue();
  });
  const baseURL = test.info().project.use.baseURL;

  for (const candidate of candidates) {
    for (const theme of candidate.themes) {
      for (const sidebarCollapsed of candidate.sidebars) {
        await selectState(page, baseURL, candidate, theme, sidebarCollapsed);
        const name = screenshotName(candidate, theme, sidebarCollapsed);
        await expect(page).toHaveScreenshot(name, { fullPage: true, animations: "disabled", maxDiffPixelRatio: 0.001 });
      }
    }
  }
});
