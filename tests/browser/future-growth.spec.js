"use strict";

const { test, expect } = require("@playwright/test");
const manifest = require("./site-manifest");
const requiresIsolatedGrowthSite = manifest.navigation_routes.includes("/publications/") &&
  manifest.navigation_routes.includes("/mathematical-notes/");

test("isolated future sections, course lifecycle, and selected records render through browser UI", async ({ page }) => {
  test.skip(!requiresIsolatedGrowthSite, "future growth assertions require the disposable synthetic site manifest");
  await page.goto("/");
  await expect(page.locator("#site-nav")).toHaveClass(/greedy-nav--compact/);
  for (const width of [320, 375, 768, 1200, 1201, 1280, 1440, 1920]) {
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
    await expect(page.locator("main")).toContainText("Synthetic");
    if (["/publications/", "/mathematical-notes/"].includes(route)) await expect(page.locator("main")).toContainText("Synthetic Evolving Work");
  }
  await page.goto("/publications/synthetic-evolving-work/");
  await expect(page.locator(".academic-resources a")).toHaveCount(2);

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
  await expect(page.locator("main")).toContainText("Synthetic Research Growth Scenario");
  await expect(page.locator("main")).toContainText("Synthetic Evolving Work");
  await page.goto("/cv/");
  for (const record of ["FUTURE 501A", "Synthetic Future Talk", "Synthetic Teaching Role", "Synthetic Evolving Work"]) {
    await expect(page.locator("main")).toContainText(record);
  }
});

test("no-JavaScript future coursework and generated routes retain all content", async ({ browser, baseURL }) => {
  test.skip(!requiresIsolatedGrowthSite, "future growth assertions require the disposable synthetic site manifest");
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto(new URL("/coursework/", baseURL).toString());
  await expect(page.locator('[data-course-card]').filter({ hasText: "FUTURE 501A" })).toHaveCount(3);
  await page.goto(new URL("/publications/", baseURL).toString());
  await expect(page.locator("main")).toContainText("Synthetic Evolving Work");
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
