"use strict";

const { test, expect } = require("@playwright/test");

const candidates = [
  { page: "home", route: "/", viewport: "desktop", width: 1440, height: 1000, themes: ["light", "dark"], sidebars: [false] },
  { page: "coursework", route: "/coursework/", viewport: "mobile", width: 390, height: 844, themes: ["light", "dark"], sidebars: [true] },
  { page: "coursework", route: "/coursework/", viewport: "desktop", width: 1440, height: 1000, themes: ["light", "dark"], sidebars: [false, true] },
  { page: "cv", route: "/cv/", viewport: "mobile", width: 390, height: 844, themes: ["light", "dark"], sidebars: [true] },
  { page: "cv", route: "/cv/", viewport: "desktop", width: 1440, height: 1000, themes: ["light", "dark"], sidebars: [false] }
];

test("representative site candidate screenshots match the pinned technical baselines", async ({ page, context }) => {
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol.startsWith("http") && url.origin !== new URL(test.info().project.use.baseURL).origin) return route.abort();
    return route.continue();
  });

  for (const candidate of candidates) {
    for (const theme of candidate.themes) {
      for (const sidebarCollapsed of candidate.sidebars) {
        await page.setViewportSize({ width: candidate.width, height: candidate.height });
        await page.goto("/", { waitUntil: "domcontentloaded" });
        await page.evaluate(([selectedTheme, collapsed]) => {
          localStorage.setItem("theme", selectedTheme);
          localStorage.setItem("profile-sidebar-collapsed", String(collapsed));
        }, [theme, sidebarCollapsed]);
        await page.goto(candidate.route, { waitUntil: "domcontentloaded" });
        await page.evaluate(() => document.fonts.ready);
        await page.evaluate(() => Promise.all([...document.images].map((image) => image.decode().catch(() => undefined))));
        await page.waitForTimeout(100);

        const name = `phase1-candidate-${candidate.page}-${candidate.viewport}-${theme}-sidebar-${sidebarCollapsed ? "collapsed" : "shown"}.png`;
        await expect(page).toHaveScreenshot(name, { fullPage: true, animations: "disabled", maxDiffPixelRatio: 0.001 });
      }
    }
  }
});
