"use strict";

const { test, expect } = require("@playwright/test");
const fixture = require("./stable-component-fixture");

const states = [
  { width: 390, height: 1000, theme: "light", sidebar: "collapsed" },
  { width: 390, height: 1000, theme: "dark", sidebar: "collapsed" },
  { width: 1440, height: 1200, theme: "light", sidebar: "shown" },
  { width: 1440, height: 1200, theme: "dark", sidebar: "collapsed" }
];

test("stable synthetic academic components match same-commit deployed CSS", async ({ page }, testInfo) => {
  const baseURL = testInfo.project.use.baseURL;
  for (const state of states) {
    await page.setViewportSize({ width: state.width, height: state.height });
    await page.goto(new URL("/", baseURL).toString(), { waitUntil: "domcontentloaded" });
    await page.setContent(fixture.html(baseURL, state), { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready);
    await expect(page.locator("#stable-academic-components")).toHaveScreenshot(
      `stable-components-${state.width}-${state.theme}-sidebar-${state.sidebar}.png`,
      { animations: "disabled", maxDiffPixelRatio: 0.001 }
    );
  }
});
