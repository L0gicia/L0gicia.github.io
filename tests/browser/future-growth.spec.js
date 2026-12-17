"use strict";

const { test, expect } = require("@playwright/test");
const path = require("node:path");
const manifest = require("./site-manifest");
const mathJaxBundle = require.resolve("mathjax/tex-mml-chtml.js");
const mathJaxFontRoot = path.dirname(require.resolve("@mathjax/mathjax-newcm-font/package.json"));
const requiresIsolatedGrowthSite = manifest.navigation_routes.includes("/publications/") &&
  manifest.navigation_routes.includes("/mathematical-notes/");

test("@synthetic-growth isolated future sections, course lifecycle, and selected records render through browser UI", async ({ page }) => {
  test.skip(!requiresIsolatedGrowthSite, "future growth assertions require the disposable synthetic site manifest");
  test.setTimeout(90000);
  await page.goto("/");
  await expect(page.locator("#site-nav")).toHaveClass(/greedy-nav--compact/);
  for (const width of [320, 375, 768, 1200, 1201, 1279, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    const menu = page.locator("#site-nav-toggle");
    await expect(menu).toBeVisible();
    await menu.click();
    for (const route of manifest.navigation_routes) {
      await expect(page.locator(`#site-nav-mobile-links a[href='${route}']`)).toBeVisible();
    }
    await expect(menu).toHaveAttribute("aria-expanded", "true");
    await page.keyboard.press("Escape");
    await expect(menu).toHaveAttribute("aria-expanded", "false");
  }
  for (const route of ["/publications/", "/mathematical-notes/", "/teaching-resources/", "/software/", "/awards-honors/"]) {
    expect(manifest.navigation_routes).toContain(route);
    await expect(page.locator(`#site-nav-mobile-links a[href='${route}']`)).toHaveCount(1);
    await page.goto(route);
    await expect(page.locator("#main")).toContainText("Synthetic");
    if (["/publications/", "/mathematical-notes/"].includes(route)) await expect(page.locator("#main")).toContainText("Synthetic Evolving Work");
  }
  await page.route("https://cdn.jsdelivr.net/npm/mathjax@4.0.0/tex-mml-chtml.js", (route) =>
    route.fulfill({ path: mathJaxBundle, contentType: "application/javascript" }));
  await page.route("https://cdn.jsdelivr.net/npm/@mathjax/mathjax-newcm-font/**", (route) => {
    const url = new URL(route.request().url());
    const relative = url.pathname.slice("/npm/@mathjax/mathjax-newcm-font/".length);
    const fontPath = path.resolve(mathJaxFontRoot, relative);
    if (fontPath.startsWith(`${mathJaxFontRoot}${path.sep}`)) return route.fulfill({ path: fontPath });
    return route.abort();
  });
  await page.goto("/publications/synthetic-evolving-work/");
  await expect(page.locator(".academic-math")).toBeVisible();
  await expect(page.locator("#MathJax-script")).toHaveAttribute("src", /mathjax@4\.0\.0/);
  await page.waitForFunction(() => document.querySelectorAll("mjx-container").length > 0, null, { timeout: 60000 });
  await expect(page.locator(".academic-resources a")).toHaveCount(2);

  await page.goto("/coursework/");
  const duplicateCourseIds = await page.locator("[data-course-card][id]").evaluateAll((elements) => {
    const ids = elements.map((element) => element.id);
    return ids.filter((id, index) => ids.indexOf(id) !== index);
  });
  expect(duplicateCourseIds).toEqual([]);
  const fall104 = page.locator("#coursework-math-h104-fall-2026");
  const spring104 = page.locator("#coursework-math-h104-spring-2027");
  const unlinked113 = page.locator("#coursework-math-h113-spring-2027");
  await expect(fall104.getByRole("link", { name: "Lecture notes", exact: true })).toHaveAttribute("href", "/mathematical-notes/math-h104/");
  await expect(spring104.getByRole("link", { name: "Lecture notes", exact: true })).toHaveAttribute("href", "/mathematical-notes/synthetic-math-h104-spring-2027/");
  await expect(unlinked113.getByRole("link", { name: "Lecture notes", exact: true })).toHaveCount(0);
  await expect(fall104).not.toHaveAttribute("id", await spring104.getAttribute("id"));
  await page.goto("/mathematical-notes/synthetic-math-h104-spring-2027/");
  await expect(page.getByRole("link", { name: "Related coursework", exact: true })).toHaveAttribute("href", "/coursework/#coursework-math-h104-spring-2027");

  await page.goto("/coursework/");
  const synthetic = page.locator('[data-course-card]').filter({ hasText: "FUTURE 501A" });
  await expect(synthetic).toHaveCount(3);
  for (const status of ["planned", "ongoing", "completed"]) {
    await expect(page.locator(`[data-course-card][data-status='${status}']`).filter({ hasText: "FUTURE 501A" })).toHaveCount(1);
  }
  await page.locator("#course-level-filter").selectOption("graduate");
  await expect(page.locator('[data-course-card][data-level="graduate"]:visible').filter({ hasText: "FUTURE 501A" })).toHaveCount(3);
  await page.locator("#course-status-filter").selectOption("ongoing");
  await expect(page.locator('[data-course-card][data-status="ongoing"]:visible').filter({ hasText: "FUTURE 501A" })).toHaveCount(1);

  await page.goto("/");
  await expect(page.locator("#main")).toContainText("Synthetic Research Growth Scenario");
  await expect(page.locator("#main")).toContainText("Synthetic Evolving Work");
  await page.goto("/cv/");
  for (const record of ["FUTURE 501A", "Synthetic Future Talk", "Synthetic Teaching Role", "Synthetic Evolving Work"]) {
    await expect(page.locator("#main")).toContainText(record);
  }
});

test("@synthetic-growth no-JavaScript future coursework and generated routes retain all content", async ({ browser, baseURL }) => {
  test.skip(!requiresIsolatedGrowthSite, "future growth assertions require the disposable synthetic site manifest");
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto(new URL("/coursework/", baseURL).toString());
  const retake = page.locator("#coursework-math-h104-spring-2027");
  await expect(retake.getByRole("link", { name: "Lecture notes", exact: true })).toHaveAttribute("href", "/mathematical-notes/synthetic-math-h104-spring-2027/");
  await page.goto(new URL("/mathematical-notes/synthetic-math-h104-spring-2027/", baseURL).toString());
  const related = page.getByRole("link", { name: "Related coursework", exact: true });
  await expect(related).toHaveAttribute("href", "/coursework/#coursework-math-h104-spring-2027");
  await related.click();
  await expect(page).toHaveURL(/\/coursework\/#coursework-math-h104-spring-2027$/);
  await expect(page.locator("#coursework-math-h104-spring-2027")).toBeVisible();
  await page.goto(new URL("/coursework/", baseURL).toString());
  await expect(page.locator('[data-course-card]').filter({ hasText: "FUTURE 501A" })).toHaveCount(3);
  await page.goto(new URL("/publications/", baseURL).toString());
  await expect(page.locator("#main")).toContainText("Synthetic Evolving Work");
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(new URL("/mathematical-notes/", baseURL).toString());
  const fallback = page.locator("#site-nav-fallback");
  await expect(fallback).toBeVisible();
  await fallback.locator("summary").click();
  for (const route of manifest.navigation_routes) {
    await expect(fallback.locator(`a[href='${route}']`)).toBeVisible();
  }
  await context.close();
});
