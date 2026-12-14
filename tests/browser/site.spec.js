"use strict";

const { test, expect } = require("@playwright/test");
const AxeBuilder = require("@axe-core/playwright").default;

const primaryRoutes = ["/portfolio/", "/talks/", "/teaching/", "/coursework/", "/cv/"];
const contentRoutes = [
  "/", "/portfolio/", "/talks/", "/teaching/", "/coursework/", "/cv/", "/terms/",
  "/portfolio/lie-algebras-decompositions/", "/portfolio/Education-130-Paper/",
  "/portfolio/collatz-non-trivial-cycles/"
];
const viewportWidths = [320, 375, 390, 430, 768, 925, 1024, 1180, 1280, 1440, 1920];

async function clickControl(page, locator, testInfo) {
  if (testInfo.project.name === "webkit-iphone17") {
    const box = await locator.boundingBox();
    expect(box, "touch control has a rendered hit target").not.toBeNull();
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
  } else {
    await locator.click();
  }
}

test.beforeEach(async ({ context }) => {
  // Third-party services are outside the UI regression suite; keep this suite deterministic.
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol.startsWith("http") && !["127.0.0.1", "localhost"].includes(url.hostname)) return route.abort();
    return route.continue();
  });
});

test("responsive routes have no overflow, duplicate IDs, or overlapping masthead controls", async ({ page }) => {
  for (const width of viewportWidths) {
    await page.setViewportSize({ width, height: 900 });
    for (const route of contentRoutes) {
      await page.goto(route);
      const result = await page.evaluate(() => {
        const visible = (element) => !!element && !!(element.offsetWidth || element.offsetHeight || element.getClientRects().length);
        const boxes = [
          document.querySelector("#site-nav-toggle"),
          document.querySelector("#profile-sidebar-toggle button"),
          document.querySelector("#theme-toggle button")
        ].filter(visible).map((element) => {
          const rect = element.getBoundingClientRect();
          return { id: element.id || element.parentElement.id, x: rect.x, y: rect.y, right: rect.right, bottom: rect.bottom };
        });
        const duplicates = [...document.querySelectorAll("[id]")].map((el) => el.id).filter((id, i, all) => all.indexOf(id) !== i);
        const overlap = [];
        for (let i = 0; i < boxes.length; i += 1) for (let j = i + 1; j < boxes.length; j += 1) {
          if (boxes[i].x < boxes[j].right && boxes[i].right > boxes[j].x && boxes[i].y < boxes[j].bottom && boxes[i].bottom > boxes[j].y) overlap.push([boxes[i].id, boxes[j].id]);
        }
        return { width: innerWidth, documentWidth: document.documentElement.scrollWidth, bodyWidth: document.body.scrollWidth, duplicates, overlap };
      });
      expect(result.documentWidth, `${route} at ${width}px`).toBeLessThanOrEqual(result.width);
      expect(result.bodyWidth, `${route} body at ${width}px`).toBeLessThanOrEqual(result.width);
      expect(result.duplicates, `${route} duplicate IDs`).toEqual([]);
      expect(result.overlap, `${route} masthead control overlap`).toEqual([]);
    }
  }
});

test("teaching cards adapt to available width and retain a narrow-screen timeline", async ({ page }) => {
  const timeline = page.locator(".teaching-timeline");
  const cardColumns = async () => page.locator(".teaching-timeline").evaluate((element) =>
    getComputedStyle(element).gridTemplateColumns.split(" ").length
  );

  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/teaching/");
  expect(await cardColumns()).toBe(1);
  expect(await timeline.evaluate((element) => getComputedStyle(element).borderLeftWidth)).not.toBe("0px");

  await page.setViewportSize({ width: 1180, height: 900 });
  await page.goto("/teaching/");
  const sidebarVisibleWidth = await timeline.evaluate((element) => element.getBoundingClientRect().width);
  const sidebarVisibleColumns = await cardColumns();
  expect(sidebarVisibleColumns).toBeGreaterThanOrEqual(1);
  expect(sidebarVisibleColumns).toBeLessThanOrEqual(3);

  await page.locator("#profile-sidebar-toggle button").click();
  await expect(page.locator("#profile-sidebar")).toBeHidden();
  const sidebarHiddenWidth = await timeline.evaluate((element) => element.getBoundingClientRect().width);
  const sidebarHiddenColumns = await cardColumns();
  expect(sidebarHiddenWidth).toBeGreaterThan(sidebarVisibleWidth);
  expect(sidebarHiddenColumns).toBeGreaterThanOrEqual(sidebarVisibleColumns);
  expect(sidebarHiddenColumns).toBeLessThanOrEqual(3);

  await page.setViewportSize({ width: 1440, height: 900 });
  const wideColumns = await cardColumns();
  expect(wideColumns).toBe(3);
  const sizes = await page.locator(".teaching-card").evaluateAll((cards) => cards.map((card) => ({
    card: card.getBoundingClientRect().width,
    container: card.parentElement.parentElement.getBoundingClientRect().width
  })));
  expect(sizes.length).toBeGreaterThan(1);
  for (const size of sizes) expect(size.card).toBeLessThan(size.container / 2);
});

test("other academic collections keep the shared width-aware card grids", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  for (const route of ["/", "/portfolio/", "/talks/", "/coursework/"]) {
    await page.goto(route);
    const profile = page.locator("#profile-sidebar-toggle button");
    if (await page.locator("#profile-sidebar").isVisible()) await profile.click();
    await expect(page.locator("#profile-sidebar")).toBeHidden();
    const grids = await page.locator(".academic-card-list, .course-groups, .academic-navigation-cards").evaluateAll((elements) => elements.map((element) => {
      const width = element.getBoundingClientRect().width;
      const columns = getComputedStyle(element).gridTemplateColumns.split(" ").length;
      const children = [...element.children].filter((child) => child.getBoundingClientRect().width > 0);
      const widestChild = Math.max(0, ...children.map((child) => child.getBoundingClientRect().width));
      return { width, columns, widestChild };
    }));
    expect(grids.length, `${route} should have an academic card grid`).toBeGreaterThan(0);
    for (const grid of grids) {
      expect(grid.columns, `${route} columns`).toBe(3);
      if (grid.columns > 1) expect(grid.widestChild, `${route} card should not fill all grid columns`).toBeLessThan(grid.width / 1.5);
    }
  }
});

test("JavaScript-disabled mobile navigation exposes every primary destination", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 375, height: 812 } });
  const page = await context.newPage();
  await page.goto("/");
  const fallback = page.locator("#site-nav-fallback");
  await expect(fallback).toBeVisible();
  await fallback.locator("summary").click();
  for (const route of primaryRoutes) {
    const link = fallback.locator(`a[href$="${route}"]`);
    await expect(link, `${route} fallback link`).toBeVisible();
    expect(await link.evaluate((element) => new URL(element.href).pathname)).toBe(route);
  }
  await context.close();
});

test("blocked localStorage does not break theme or profile controls", async ({ page }) => {
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.addInitScript(() => {
    Object.defineProperty(window, "localStorage", {
      configurable: false,
      get() { throw new DOMException("Storage is blocked", "SecurityError"); }
    });
  });
  await page.goto("/");
  const theme = page.locator("#theme-toggle button");
  await expect(theme).toBeVisible();
  const before = await page.locator("html").getAttribute("data-theme");
  await clickControl(page, theme, { project: { name: "chromium" } });
  const after = await page.locator("html").getAttribute("data-theme");
  expect(after).not.toBe(before);
  const profile = page.locator("#profile-sidebar-toggle button");
  await clickControl(page, profile, { project: { name: "chromium" } });
  await expect(page.locator("html")).toHaveClass(/profile-sidebar-collapsed/);
  expect(errors).toEqual([]);
});

test("theme is applied before styled paint and persists across navigation without bright background frames", async ({ page }) => {
  await page.addInitScript(() => {
    try { if (!localStorage.getItem("theme")) localStorage.setItem("theme", "dark"); } catch (error) { /* test setup may run in a restricted browser */ }
    window.__backgroundFrames = [];
    document.addEventListener("DOMContentLoaded", () => {
      let frames = 0;
      const sample = () => {
        window.__backgroundFrames.push({
          root: getComputedStyle(document.documentElement).backgroundColor,
          body: document.body ? getComputedStyle(document.body).backgroundColor : "unavailable",
          theme: document.documentElement.getAttribute("data-theme")
        });
        frames += 1;
        if (frames < 20) requestAnimationFrame(sample);
      };
      requestAnimationFrame(sample);
    });
  });
  await page.route("**/assets/css/main.css*", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 300));
    await route.continue();
  });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#474747");
  const navMenu = page.locator("#site-nav-toggle");
  if (await navMenu.isVisible()) {
    await navMenu.click();
    await page.locator('#site-nav-hidden-links a[href$="/talks/"]').click();
  } else {
    await page.locator('#site-nav .visible-links a[href$="/talks/"]').click();
  }
  await expect(page).toHaveURL(/\/talks\/$/);
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#474747");
  await page.waitForTimeout(400);
  const frames = await page.evaluate(() => window.__backgroundFrames || []);
  expect(frames.length).toBeGreaterThan(0);
  expect(frames.every((frame) => frame.theme === "dark" && frame.root === "rgb(71, 71, 71)" && frame.body === "rgb(71, 71, 71)"), JSON.stringify(frames)).toBe(true);
});

test("profile sidebar preference and theme preference persist and can be changed independently", async ({ page }, testInfo) => {
  await page.addInitScript(() => {
    try { if (!localStorage.getItem("theme")) localStorage.setItem("theme", "dark"); } catch (error) { /* ignored */ }
    try { if (!localStorage.getItem("profile-sidebar-collapsed")) localStorage.setItem("profile-sidebar-collapsed", "true"); } catch (error) { /* ignored */ }
  });
  await page.setViewportSize({ width: 402, height: 874 });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator("html")).toHaveClass(/profile-sidebar-collapsed/);
  await expect(page.locator("#profile-sidebar")).toBeHidden();
  const profile = page.locator("#profile-sidebar-toggle button");
  await clickControl(page, profile, testInfo);
  await expect(page.locator("#profile-sidebar")).toBeVisible();
  const theme = page.locator("#theme-toggle button");
  await clickControl(page, theme, testInfo);
  await expect(page.locator("html")).not.toHaveAttribute("data-theme", "dark");
  await page.goto("/talks/");
  await expect(page.locator("html")).not.toHaveAttribute("data-theme", "dark");
  await expect(page.locator("#profile-sidebar")).toBeVisible();
  await page.goBack();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.locator("html")).not.toHaveAttribute("data-theme", "dark");
  await expect(page.locator("#profile-sidebar")).toBeVisible();
  await page.goForward();
  await expect(page).toHaveURL(/\/talks\/$/);
  await expect(page.locator("html")).not.toHaveAttribute("data-theme", "dark");
});

test("mobile menu opens from a touch or pointer, exposes every primary page, and closes after navigation", async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 402, height: 874 });
  await page.goto("/");
  const menuButton = page.locator("#site-nav-toggle");
  await expect(menuButton).toBeVisible();
  const box = await menuButton.boundingBox();
  expect(box.width).toBeGreaterThanOrEqual(44);
  expect(box.height).toBeGreaterThanOrEqual(44);
  await clickControl(page, menuButton, testInfo);
  await expect(menuButton).toHaveAttribute("aria-expanded", "true");
  for (const route of primaryRoutes) {
    const hiddenLink = page.locator(`#site-nav-hidden-links a[href$="${route}"]`);
    const visibleLink = page.locator(`#site-nav .visible-links a[href$="${route}"]`);
    const reachable = (await hiddenLink.count()) > 0 ? hiddenLink : visibleLink;
    await expect(reachable, `${route} reachable from mobile navigation`).toBeVisible();
  }
  await page.locator('#site-nav-hidden-links a[href$="/talks/"]').click();
  await expect(page).toHaveURL(/\/talks\/$/);
  await expect(menuButton).toHaveAttribute("aria-expanded", "false");
});

test("mobile CV section links retain 44px touch targets", async ({ page }) => {
  await page.setViewportSize({ width: 402, height: 874 });
  await page.goto("/cv/");
  const targets = await page.locator(".academic-cv-navigation li > a").evaluateAll((links) => links.map((link) => {
    const rect = link.getBoundingClientRect();
    return { label: link.textContent.trim(), width: rect.width, height: rect.height };
  }));
  expect(targets.length).toBeGreaterThan(0);
  for (const target of targets) {
    expect(target.width, `${target.label} width`).toBeGreaterThanOrEqual(44);
    expect(target.height, `${target.label} height`).toBeGreaterThanOrEqual(44);
  }
});

test("coursework filters remain functional and report the visible count", async ({ page }) => {
  await page.goto("/coursework/");
  await page.locator("#course-level-filter").selectOption("graduate");
  await expect(page.locator("#course-filter-result")).toHaveText("Showing 1 of 17 courses and studies.");
  await expect(page.locator('[data-course-card][data-level="graduate"]')).toBeVisible();
  await page.locator("#course-filters button[type=reset]").click();
  await expect(page.locator("#course-filter-result")).toHaveText("Showing 17 of 17 courses and studies.");
});

test("keyboard users can reach and open navigation with visible focus", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  const menu = page.locator("#site-nav-toggle");
  for (let i = 0; i < 12; i += 1) {
    if (await menu.evaluate((element) => element === document.activeElement)) break;
    await page.keyboard.press("Tab");
  }
  await expect(menu).toBeFocused();
  const focusStyle = await menu.evaluate((element) => ({
    style: getComputedStyle(element).outlineStyle,
    width: getComputedStyle(element).outlineWidth,
    color: getComputedStyle(element).outlineColor
  }));
  expect(focusStyle.style).not.toBe("none");
  expect(parseFloat(focusStyle.width)).toBeGreaterThanOrEqual(3);
  await page.keyboard.press("Enter");
  await expect(menu).toHaveAttribute("aria-expanded", "true");
  await expect(page.locator("#site-nav-hidden-links a").first()).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(menu).toHaveAttribute("aria-expanded", "false");
  await expect(menu).toBeFocused();
});

test("reduced-motion preference suppresses initial motion and smooth scrolling", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const motion = await page.evaluate(() => ({
    scroll: getComputedStyle(document.documentElement).scrollBehavior,
    mastheadAnimation: getComputedStyle(document.querySelector(".masthead")).animationDuration,
    contentAnimation: getComputedStyle(document.querySelector("#main")).animationDuration,
    footerAnimation: getComputedStyle(document.querySelector(".page__footer")).animationDuration
  }));
  expect(motion.scroll).toBe("auto");
  for (const duration of [motion.mastheadAnimation, motion.contentAnimation, motion.footerAnimation]) {
    expect(parseFloat(duration)).toBeLessThanOrEqual(0.00001);
  }
});

test("WCAG 2.2 AA accessibility and contrast checks pass on primary pages in both themes", async ({ page }) => {
  for (const theme of ["light", "dark"]) {
    await page.addInitScript((value) => {
      try { localStorage.setItem("theme", value); } catch (error) { /* ignored */ }
    }, theme);
    for (const route of ["/", "/portfolio/", "/coursework/", "/talks/", "/teaching/", "/cv/", "/terms/"]) {
      await page.goto(route);
      if (theme === "dark") await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
      else await expect(page.locator("html")).not.toHaveAttribute("data-theme", "dark");
      const results = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
        .analyze();
      expect(results.violations, `${route} ${theme}: ${JSON.stringify(results.violations.map((issue) => ({ id: issue.id, nodes: issue.nodes.map((node) => node.target) })))}`).toEqual([]);
    }
  }
});
