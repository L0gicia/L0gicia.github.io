"use strict";

const { test, expect } = require("@playwright/test");

test("deployed navigation reaches coursework, filters work, and CV download is present", async ({ page, baseURL }) => {
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await expect(page.locator(".academic-home__title")).toHaveText("Mathematics and STEM Education");

  const courseworkLink = page.locator("#site-nav").getByRole("link", { name: "Coursework", exact: true });
  await expect(courseworkLink).toBeVisible();
  await courseworkLink.click();
  await expect(page).toHaveURL(new URL("coursework/", baseURL).toString());
  await expect(page.locator("#course-filter-result")).toHaveText("Showing all 17 courses and studies.");
  await page.locator("#course-level-filter").selectOption("graduate");
  await expect(page.locator("#course-filter-result")).toHaveText("Showing 1 of 17 courses and studies.");
  await page.locator("#course-filters button[type=reset]").click();
  await expect(page.locator("#course-filter-result")).toHaveText("Showing 17 of 17 courses and studies.");

  const visibleCvLink = page.locator("#site-nav").getByRole("link", { name: "CV", exact: true });
  if (await visibleCvLink.isVisible()) {
    await visibleCvLink.click();
  } else {
    const menuToggle = page.locator("#site-nav-toggle");
    await expect(menuToggle).toBeVisible();
    await menuToggle.click();
    await page.locator("#site-nav-mobile-links").getByRole("link", { name: "CV", exact: true }).click();
  }
  await expect(page).toHaveURL(new URL("cv/", baseURL).toString());
  await expect(page.getByRole("link", { name: "Download PDF CV" })).toHaveAttribute("href", /files\/cv\.pdf/);
});
