"use strict";

const candidates = [
  { page: "home", route: "/", viewport: "desktop", width: 1440, height: 1000, themes: ["light", "dark"], sidebars: [false] },
  { page: "coursework", route: "/coursework/", viewport: "mobile", width: 390, height: 844, themes: ["light", "dark"], sidebars: [true] },
  { page: "coursework", route: "/coursework/", viewport: "desktop", width: 1440, height: 1000, themes: ["light", "dark"], sidebars: [false, true] },
  { page: "cv", route: "/cv/", viewport: "mobile", width: 390, height: 844, themes: ["light", "dark"], sidebars: [true] },
  { page: "cv", route: "/cv/", viewport: "desktop", width: 1440, height: 1000, themes: ["light", "dark"], sidebars: [false] }
];

function screenshotName(candidate, theme, sidebarCollapsed) {
  return `phase1-candidate-${candidate.page}-${candidate.viewport}-${theme}-sidebar-${sidebarCollapsed ? "collapsed" : "shown"}.png`;
}

async function selectState(page, baseURL, candidate, theme, sidebarCollapsed) {
  await page.setViewportSize({ width: candidate.width, height: candidate.height });
  await page.goto(new URL("/", baseURL).toString(), { waitUntil: "domcontentloaded" });
  await page.evaluate(([selectedTheme, collapsed]) => {
    localStorage.setItem("theme", selectedTheme);
    localStorage.setItem("profile-sidebar-collapsed", String(collapsed));
  }, [theme, sidebarCollapsed]);
  await page.goto(new URL(candidate.route, baseURL).toString(), { waitUntil: "domcontentloaded" });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => Promise.all([...document.images].map((image) => image.decode().catch(() => undefined))));
  await page.waitForTimeout(100);
}

module.exports = { candidates, screenshotName, selectState };
