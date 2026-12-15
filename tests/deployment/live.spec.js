"use strict";

const { test, expect } = require("@playwright/test");
const sourceManifest = require("../browser/site-manifest");

test("deployed navigation reaches coursework, filters work, and CV download is present", async ({ page, baseURL }) => {
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await expect(page.locator(".academic-home__title")).toHaveText("Mathematics and STEM Education");

  const coursework = sourceManifest.navigation.find((item) => item.route === "/coursework/");
  expect(coursework, "coursework remains an active canonical navigation destination").toBeTruthy();
  const courseworkLink = page.locator("#site-nav").getByRole("link", { name: coursework.label, exact: true });
  await expect(courseworkLink).toBeVisible();
  await courseworkLink.click();
  await expect(page).toHaveURL(new URL("coursework/", baseURL).toString());
  const total = sourceManifest.coursework.total;
  const graduate = sourceManifest.coursework.by_level.graduate || 0;
  await expect(page.locator("[data-course-card]")).toHaveCount(total);
  await expect(page.locator("#course-filter-result")).toHaveText(`Showing all ${total} courses and studies.`);
  await page.locator("#course-level-filter").selectOption("graduate");
  await expect(page.locator("#course-filter-result")).toHaveText(`Showing ${graduate} of ${total} courses and studies.`);
  await expect(page.locator('[data-course-card][data-level="graduate"]:visible')).toHaveCount(graduate);
  await page.locator("#course-filters button[type=reset]").click();
  await expect(page.locator("#course-filter-result")).toHaveText(`Showing ${total} of ${total} courses and studies.`);
  await expect(page.locator("[data-course-card]:visible")).toHaveCount(total);

  await page.goto(new URL("cv/", baseURL).toString(), { waitUntil: "domcontentloaded" });
  await expect(page).toHaveURL(new URL("cv/", baseURL).toString());
  await expect(page.getByRole("link", { name: "Download PDF CV" })).toHaveAttribute("href", /files\/cv\.pdf/);
});
