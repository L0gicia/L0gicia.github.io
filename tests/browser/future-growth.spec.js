"use strict";

const { test, expect } = require("@playwright/test");
const manifest = require("./site-manifest");

test("isolated future sections, course lifecycle, and selected records render through browser UI", async ({ page }) => {
  await page.goto("/");
  for (const route of ["/publications/", "/mathematical-notes/", "/teaching-resources/", "/software/", "/awards-honors/"]) {
    expect(manifest.navigation_routes).toContain(route);
    await expect(page.locator(`#site-nav a[href='${route}']`)).toHaveCount(1);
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
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto(new URL("/coursework/", baseURL).toString());
  await expect(page.locator('[data-course-card]').filter({ hasText: "FUTURE 501A" })).toHaveCount(3);
  await page.goto(new URL("/publications/", baseURL).toString());
  await expect(page.locator("main")).toContainText("Synthetic Evolving Work");
  await context.close();
});
