"use strict";

const { test, expect } = require("@playwright/test");
const AxeBuilder = require("@axe-core/playwright").default;
const path = require("node:path");
const sourceManifest = require("./site-manifest");
const mathJaxBundle = require.resolve("mathjax/tex-mml-chtml.js");
const mathJaxFontRoot = path.dirname(require.resolve("@mathjax/mathjax-newcm-font/package.json"));

const primaryRoutes = sourceManifest.navigation_routes;
const contentRoutes = sourceManifest.routes;
const mobileNavigationCount = sourceManifest.navigation.length;
const graduateCourseCount = sourceManifest.coursework.by_level.graduate || 0;
const totalCourseCount = sourceManifest.coursework.total;
const viewportWidths = [320, 375, 390, 430, 768, 925, 1024, 1180, 1280, 1440, 1920];

test("Math Notes exposes the four approved PDFs and their canonical detail pages", async ({ page, request }) => {
  await page.goto("/mathematical-notes/");
  await expect(page.getByRole("heading", { name: "Mathematical Notes", exact: true })).toBeVisible();
  const notes = [
    ["h104", "MATH_H104_Notes.pdf"],
    ["h113", "MATH_H113_Notes.pdf"],
    ["125a", "MATH_125A_Notes.pdf"],
    ["128a", "MATH_128A_Notes.pdf"],
  ];
  for (const [slug, filename] of notes) {
    const route = `/mathematical-notes/math-${slug}/`;
    const item = page.locator(".academic-long-form-index li").filter({ has: page.locator(`h2 a[href='${route}']`) });
    await expect(item).toHaveCount(1);
    await expect(item.getByRole("link", { name: "Download PDF" })).toHaveAttribute("href", `/files/${filename}`);
    const response = await request.get(`/files/${filename}`);
    expect(response.ok()).toBe(true);
    expect((await response.body()).subarray(0, 5).toString()).toBe("%PDF-");
    await page.goto(route);
    await expect(page.locator(".academic-record-content").getByRole("link", { name: "Download PDF" })).toHaveAttribute("href", `/files/${filename}`);
    await page.goto("/mathematical-notes/");
  }
});

test("footer identifies the timestamp as the site build date", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator(".page__footer-copyright")).toContainText(/Site built on \d{4}-\d{2}-\d{2}/);
});

test("public academic routes emit specific descriptions and truthful metadata", async ({ page }) => {
  const cases = [
    ["/", "I am a second-year undergraduate studying mathematics at the University of California, Berkeley, with a CalTeach minor in progress."],
    ["/coursework/", "A curated view of selected completed, ongoing, and planned mathematics and STEM education coursework, directed reading, and independent study."],
    ["/cv/", "Curriculum vitae of David Ni, a mathematics undergraduate at the University of California, Berkeley."],
    ["/portfolio/lie-algebras-decompositions/", "Fall 2026 Directed Reading Program. An expository derivation of the tensor product decomposition for irreducible sl(2, ℂ) modules using Weyl’s theorem and weight spaces."],
  ];
  for (const [route, description] of cases) {
    await page.goto(route);
    await expect(page.locator('meta[name="description"]').first()).toHaveAttribute("content", description);
    const canonical = await page.locator('link[rel="canonical"]').getAttribute("href");
    await expect(page.locator('meta[property="og:url"]')).toHaveAttribute("content", canonical);
    await expect(page.locator('meta[property="og:description"]')).toHaveAttribute("content", description);
    const previewImage = await page.locator('meta[property="og:image"]').getAttribute("content");
    expect(previewImage).toMatch(/^https:\/\/l0gicia\.github\.io\/images\/favicon-512x512\.png$/);
    const previewResponse = await page.request.get(previewImage);
    expect(previewResponse.ok()).toBe(true);
    expect(previewResponse.headers()["content-type"]).toContain("image/png");
    const graph = await page.locator('script[type="application/ld+json"]').allTextContents();
    const identity = graph.map((json) => JSON.parse(json)).find((item) => item["@type"] === "Person");
    expect(identity).toMatchObject({ name: "David Ni", sameAs: ["https://github.com/L0gicia"] });
    if (route.startsWith("/portfolio/")) {
      const work = graph.map((json) => JSON.parse(json)).find((item) => item["@type"] === "ScholarlyArticle");
      expect(work).toMatchObject({ name: "Decompositions of Vₙ ⊗ Vₘ as Irreducible sl(2, ℂ) Modules", url: canonical, description, author: { "@type": "Person", name: "David Ni" } });
    }
  }
});

test("Google Analytics loader and existing config appear once in the homepage head", async ({ page }) => {
  await page.goto("/");
  const loader = 'script[src="https://www.googletagmanager.com/gtag/js?id=G-RH2RTHY6RD"]';
  await expect(page.locator(`head ${loader}`)).toHaveCount(1);
  await expect(page.locator(`body ${loader}`)).toHaveCount(0);

  const configCount = (scripts) => scripts.reduce((count, script) => count + (script.textContent.match(/gtag.{0,120}config.{0,80}G-RH2RTHY6RD/g) || []).length, 0);
  expect(await page.locator("head script").evaluateAll(configCount)).toBe(1);
  expect(await page.locator("body script").evaluateAll(configCount)).toBe(0);
});

test("Basement opens after three pointer activations and returns to the academic site", async ({ page }, testInfo) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const entrance = page.getByRole("button", { name: "Open the Basement entrance" });
  const invitation = page.locator("#basement-invitation");
  await expect(invitation).toBeHidden();
  await expect(page.locator("#basement-hint")).toHaveCount(0);
  await expect(entrance).toHaveText("");
  await expect(entrance.locator("svg")).toHaveCount(1);
  await expect(page.locator(".basement-entry")).not.toContainText(/quiet-corner|click or tap|basement entrance/i);
  for (const viewport of [{ width: 1440, height: 900 }, { width: 402, height: 874 }]) {
    await page.setViewportSize(viewport);
    const box = await entrance.boundingBox();
    expect(box.width, `entrance width at ${viewport.width}px`).toBeGreaterThanOrEqual(44);
    expect(box.height, `entrance height at ${viewport.width}px`).toBeGreaterThanOrEqual(44);
    const iconBox = await entrance.locator("svg").boundingBox();
    expect(iconBox.width).toBe(8);
    expect(iconBox.height).toBe(8);
  }
  await entrance.scrollIntoViewIfNeeded();
  await clickControl(page, entrance, testInfo);
  await expect(invitation).toBeHidden();
  await expect(page.locator("#basement-status")).toHaveText("Two more clicks needed.");
  await clickControl(page, entrance, testInfo);
  await expect(invitation).toBeHidden();
  await expect(page.locator("#basement-status")).toHaveText("One more click needed.");
  await clickControl(page, entrance, testInfo);
  await expect(invitation).toBeVisible();
  await expect(entrance).toHaveAttribute("aria-expanded", "true");
  await expect(page.getByRole("link", { name: "Enter The Codex Basement" })).toBeVisible();
  await clickControl(page, page.getByRole("link", { name: "Enter The Codex Basement" }), testInfo);
  await expect(page).toHaveURL(/\/basement\/$/);
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute("content", "noindex, nofollow");
  await expect(page.locator('meta[property="og:image"]')).toHaveCount(0);
  await expect(page.locator('meta[name="twitter:image"]')).toHaveCount(0);
  await expect(page.locator('link[rel="canonical"]')).toHaveAttribute("href", /https?:\/\/[^/]+\/basement\/$/);
  await expect(page.locator("h1")).toHaveCount(1);
  await expect(page.locator("h1")).toHaveText("The Codex Basement");
  await expect(page.locator('link[rel="stylesheet"][href*="basement.css"]')).toHaveCount(1);
  await expect(page.getByRole("heading", { name: "Entirely AI-Generated" })).toBeVisible();
  await expect(page.locator(".basement__disclosure p")).toHaveText("All creative works, artwork, humor, writing, and design within The Codex Basement are generated by artificial intelligence. This space is an experimental showcase of AI creativity and does not represent David Ni's academic work, research, or personal views.");
  await page.getByRole("link", { name: "Return to the academic site" }).click();
  await expect(page).toHaveURL(/\/$/);
});

test("keyboard opens Basement immediately and no-JavaScript exposes a direct fallback", async ({ browser, page }) => {
  await page.goto("/");
  const trigger = page.getByRole("button", { name: "Open the Basement entrance" });
  await trigger.focus();
  const focusStyle = await trigger.evaluate((button) => ({ outlineStyle: getComputedStyle(button).outlineStyle, outlineWidth: getComputedStyle(button).outlineWidth }));
  expect(focusStyle.outlineStyle).not.toBe("none");
  expect(parseFloat(focusStyle.outlineWidth)).toBeGreaterThanOrEqual(3);
  await page.keyboard.press("Enter");
  await expect(page.locator("#basement-invitation")).toBeVisible();
  const noJsContext = await browser.newContext({ javaScriptEnabled: false });
  const noJsPage = await noJsContext.newPage();
  await noJsPage.goto(page.url());
  const noJsTrigger = noJsPage.locator("#basement-door");
  await expect(noJsTrigger).toBeHidden();
  await expect(noJsTrigger).toHaveAttribute("hidden", "");
  expect(await noJsTrigger.evaluate((button) => getComputedStyle(button).display)).toBe("none");
  await expect(noJsPage.locator("noscript").getByRole("link", { name: "Enter The Codex Basement" })).toBeVisible();
  await noJsContext.close();
});

test("Basement stays out of academic navigation, sitemap, and ordinary-page assets", async ({ page, request }) => {
  const basementRequests = [];
  page.on("request", (requestEvent) => {
    if (/basement\.(css|js)|basement-entry\.js/.test(new URL(requestEvent.url()).pathname)) basementRequests.push(new URL(requestEvent.url()).pathname);
  });
  for (const route of ["/", "/coursework/", "/portfolio/", "/cv/"]) {
    await page.goto(route);
    await expect(page.locator("#site-nav")).not.toContainText("Basement");
    await expect(page.locator("link[rel='stylesheet'][href*='basement']")).toHaveCount(0);
    await expect(page.locator("script[src*='basement-entry']")).toHaveCount(route === "/" ? 1 : 0);
    await expect(page.locator(".basement")).toHaveCount(0);
    await expect(page.locator("body")).not.toContainText("A proof with a loose thread");
  }
  const sitemap = await request.get("/sitemap.xml");
  expect(sitemap.ok(), "sitemap route responds successfully").toBe(true);
  expect(await sitemap.text()).not.toContain("/basement/");
  expect(basementRequests.filter((asset) => asset.endsWith("basement.css"))).toEqual([]);
  expect(basementRequests.filter((asset) => asset.endsWith("basement-entry.js"))).toEqual(["/assets/js/basement-entry.js"]);
});

test("web CV coursework matches canonical selected status and term records", async ({ page }) => {
  await page.goto("/cv/");
  const section = page.locator("#coursework");
  const selected = sourceManifest.coursework.cv_selected;
  expect(selected.length).toBeGreaterThan(0);
  const courseList = section.locator(".academic-cv-course-list");
  const items = courseList.locator("li");
  await expect(courseList).toHaveCount(2);
  await expect(items).toHaveCount(selected.length);
  await expect(section.locator(".academic-card__eyebrow")).toHaveText([
    "Completed · Mathematics",
    "Planned · Mathematics",
  ]);
  const codeCounts = new Map();
  for (const course of selected) codeCounts.set(course.code, (codeCounts.get(course.code) || 0) + 1);
  for (const [code, count] of codeCounts) {
    const occurrences = section.getByText(code, { exact: true });
    expect(await occurrences.count()).toBe(count);
    const lines = await Promise.all(Array.from({ length: count }, (_, index) => occurrences.nth(index).locator("xpath=ancestor::li").innerText()));
    for (const course of selected.filter((record) => record.code === code)) {
      const signature = [course.name, course.term].filter(Boolean);
      expect(lines.some((line) => signature.every((value) => line.includes(value)))).toBe(true);
    }
  }
  for (const item of await items.all()) {
    await expect(item).not.toContainText(/\b(?:Completed|Planned|Ongoing)\b/);
  }
  for (const width of [375, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(courseList.first()).toHaveCSS("display", "block");
    for (const item of await items.all()) {
      await expect(item).toHaveCSS("overflow-wrap", "anywhere");
      const dimensions = await item.evaluate((element) => ({ scrollWidth: element.scrollWidth, clientWidth: element.clientWidth }));
      expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
    }
  }
});

async function clickControl(page, locator, testInfo) {
  if (testInfo.project.name === "webkit-iphone17") {
    const box = await locator.boundingBox();
    expect(box, "touch control has a rendered hit target").not.toBeNull();
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
  } else {
    await locator.click();
  }
}

test.beforeEach(async ({ context }, testInfo) => {
  // Third-party services are outside the UI regression suite; keep this suite deterministic.
  context.allowMathJaxTestAssets = false;
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    const isMathJaxTestAsset = testInfo.title.startsWith("MathJax renders opted-in TeX") && context.allowMathJaxTestAssets && url.origin === "https://cdn.jsdelivr.net";
    if (isMathJaxTestAsset && url.pathname === "/npm/mathjax@4.0.0/tex-mml-chtml.js") {
      return route.fulfill({ path: mathJaxBundle, contentType: "application/javascript" });
    }
    const fontPrefix = "/npm/@mathjax/mathjax-newcm-font/";
    if (isMathJaxTestAsset && url.pathname.startsWith(fontPrefix)) {
      const assetPath = path.resolve(mathJaxFontRoot, url.pathname.slice(fontPrefix.length));
      if (assetPath.startsWith(`${mathJaxFontRoot}${path.sep}`)) return route.fulfill({ path: assetPath });
    }
    if (url.protocol.startsWith("http") && !["127.0.0.1", "localhost"].includes(url.hostname)) return route.abort();
    return route.continue();
  });
});

test("MathJax renders opted-in TeX pages, preserves blocked-CDN fallback, and stays off other routes", async ({ page, context }) => {
  test.setTimeout(90000);
  const mathjaxRequests = [];
  const failedMathJaxRequests = [];
  page.on("request", (request) => {
    if (request.url().includes("mathjax@4.0.0")) mathjaxRequests.push(request.url());
  });
  page.on("requestfailed", (request) => {
    if (request.url().includes("mathjax@4.0.0")) failedMathJaxRequests.push({ url: request.url(), error: request.failure()?.errorText });
  });

  await page.goto("/cv/");
  await expect(page.locator("#MathJax-script")).toHaveAttribute("src", /mathjax@4\.0\.0/);
  await expect(page.locator("body")).toContainText("\\mathfrak{sl}(2,\\mathbb{C})");
  expect(await page.evaluate(() => window.MathJax.tex.inlineMath)).toContainEqual(["$", "$"]);
  await expect(page.locator("mjx-container")).toHaveCount(0);

  context.allowMathJaxTestAssets = true;
  await page.goto("/cv/");
  try {
    await page.waitForFunction(() => document.querySelectorAll("mjx-container").length > 0, null, { timeout: 60000 });
  } catch (error) {
    throw new Error(`${error.message}\nMathJax requests: ${JSON.stringify(mathjaxRequests)}\nFailed requests: ${JSON.stringify(failedMathJaxRequests)}`);
  }
  expect(await page.locator("mjx-container").count()).toBeGreaterThan(0);

  await page.goto("/__dev/style-guide/");
  await expect(page.locator("#MathJax-script")).toHaveAttribute("src", /mathjax@4\.0\.0/);
  await expect(page.getByText("Synthetic MathJax equation")).toBeVisible();
  await page.waitForFunction(() => document.querySelectorAll("mjx-container").length > 0, null, { timeout: 60000 });

  const beforePlainPage = mathjaxRequests.length;
  await page.goto("/portfolio/");
  await expect(page.locator("#MathJax-script")).toHaveCount(0);
  expect(mathjaxRequests).toHaveLength(beforePlainPage);
});

test("profile links use local SVG icons without the unused Academicons stylesheet", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator('link[href*="academicons"]')).toHaveCount(0);
  const icons = page.locator("#profile-sidebar .author__urls svg.profile-social-icon");
  await expect(icons).not.toHaveCount(0);
  await expect(icons.first()).toHaveAttribute("aria-hidden", "true");
  await expect(icons.first()).toHaveAttribute("width", "1.25em");
  await expect(icons.first()).toHaveAttribute("height", "1em");
});

for (const width of viewportWidths) {
  test(`responsive routes have no overflow, duplicate IDs, or overlapping masthead controls at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    for (const route of contentRoutes) {
      await test.step(`load ${route} at ${width}px and check layout`, async () => {
        const navigationStartedAt = Date.now();
        const response = await page.goto(route);
        const navigationDurationMs = Date.now() - navigationStartedAt;
        test.info().annotations.push({
          type: "responsive-route-navigation",
          description: `${route} at ${width}px loaded in ${navigationDurationMs}ms (HTTP ${response?.status() ?? "no response"})`
        });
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
      });
    }
  });
}

test("development styleguide exposes the documented component variants and synthetic fixture states", async ({ page }) => {
  await page.setViewportSize({ width: 1180, height: 900 });
  await page.goto("/__dev/style-guide/");
  await expect(page.getByRole("heading", { name: "Design System Showcase" })).toBeVisible();
  for (const label of ["Theme Tokens", "Content States", "Presentation Variants", "Responsive Panel Composition", "Page Structures and Mathematical Writing", "Controls and Inline Components"]) {
    await expect(page.getByRole("heading", { name: label })).toBeVisible();
  }
  for (const fixture of ["Synthetic single entry", "Synthetic entry Alpha", "Synthetic Long Title"]) {
    await expect(page.getByText(fixture, { exact: false }).first()).toBeVisible();
  }
  await expect(page.locator(".academic-empty-state")).toBeVisible();
  const minimalCard = page.locator("#styleguide-minimal-records .academic-record-card");
  await expect(minimalCard).toHaveCount(1);
  await expect(minimalCard.locator(".academic-card__summary, .academic-card__eyebrow, .academic-resources, .academic-tags")).toHaveCount(0);
  await expect(page.locator("#styleguide-many-records .academic-record-card")).toHaveCount(8);
  await expect(page.locator("#styleguide-many-records .academic-resources a")).toHaveCount(2);
  await expect(page.locator("#styleguide-profile-icons svg")).toHaveCount(2);
  await expect(page.getByRole("heading", { name: "Configured future section example" }).locator("..").locator(".academic-publication-list")).toBeVisible();
  await expect(page.locator(".academic-timeline")).toBeVisible();
  await expect(page.locator(".academic-record-list")).toBeVisible();
  await expect(page.locator(".academic-pdf-embed iframe")).toHaveAttribute("title", /styleguide PDF/);
  await expect(page.locator(".math-statement").first()).toBeVisible();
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
      const style = getComputedStyle(element);
      const columns = style.display === "grid" ? style.gridTemplateColumns.split(" ").length : Number(style.columnCount);
      const children = [...element.children].filter((child) => child.getBoundingClientRect().width > 0);
      const widestChild = Math.max(0, ...children.map((child) => child.getBoundingClientRect().width));
      const compactPanel = Boolean(element.closest(".academic-home__navigation"));
      return { width, columns, widestChild, compactPanel };
    }));
    expect(grids.length, `${route} should have an academic card grid`).toBeGreaterThan(0);
    for (const grid of grids) {
      expect(grid.columns, `${route} columns`).toBe(grid.compactPanel ? 2 : 3);
      if (grid.columns > 1) expect(grid.widestChild, `${route} card should not fill all grid columns`).toBeLessThan(grid.width / (grid.columns === 2 ? 1.45 : 1.5));
    }
  }
});

test("shared sans-serif typography and compact lead panels follow available content width", async ({ page }) => {
  for (const route of ["/", "/cv/"]) {
    for (const width of [390, 1024, 1180, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(route);
      // This test exercises both layouts at every viewport. Reset any saved
      // collapsed preference from the previous iteration so its baseline is
      // deterministic across browser engines.
      const profileToggle = page.locator("#profile-sidebar-toggle button");
      if (width >= 925 && await profileToggle.getAttribute("aria-expanded") !== "true") {
        await profileToggle.click();
        await expect(page.locator("#profile-sidebar")).toBeVisible();
      }
      const check = async (collapsed) => {
        const measurements = await page.evaluate(({ leadSelector }) => {
          const bodyStyle = getComputedStyle(document.body);
          const layout = document.querySelector(leadSelector);
          const rects = [...layout.children].map((element) => {
            const rect = element.getBoundingClientRect();
            return { x: rect.x, y: rect.y, right: rect.right, bottom: rect.bottom, width: rect.width };
          });
          return {
            font: bodyStyle.fontFamily,
            rootFontSize: parseFloat(getComputedStyle(document.documentElement).fontSize),
            lineHeightRatio: parseFloat(bodyStyle.lineHeight) / parseFloat(bodyStyle.fontSize),
            layoutWidth: layout.getBoundingClientRect().width,
            columns: getComputedStyle(layout).gridTemplateColumns.split(" ").length,
            rects
          };
        }, { leadSelector: route === "/" ? ".academic-home__lead" : ".academic-cv__lead" });
        expect(measurements.font, `${route} ${width}px`).toContain("sans-serif");
        expect(measurements.font, `${route} ${width}px`).not.toContain("Times New Roman");
        expect(measurements.lineHeightRatio).toBeCloseTo(1.5, 2);
        expect(measurements.rects).toHaveLength(2);
        const shouldPair = measurements.layoutWidth >= 48 * measurements.rootFontSize;
        expect(measurements.columns, `${route} ${width}px sidebar=${collapsed}`).toBe(shouldPair ? 2 : 1);
        if (shouldPair) {
          expect(measurements.rects[0].y).toBe(measurements.rects[1].y);
          expect(measurements.rects[0].right).toBeLessThanOrEqual(measurements.rects[1].x);
        } else {
          expect(measurements.rects[0].bottom).toBeLessThanOrEqual(measurements.rects[1].y);
        }
      };

      await check(false);
      if (width >= 925) {
        await profileToggle.click();
        await expect(page.locator("#profile-sidebar")).toBeHidden();
        await check(true);
      }
    }
  }

  await page.goto("/coursework/");
  await expect(page.locator(".course-row__title").filter({ hasText: "Special Topics in European History (CalTeach)" })).toBeVisible();
});

test("JavaScript-disabled mobile navigation exposes every primary destination", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 375, height: 812 } });
  const page = await context.newPage();
  await page.goto("/");
  for (const width of [320, 375, 768, 1024, 1180, 1279, 1280, 1920]) {
    await page.setViewportSize({ width, height: 812 });
    if (width <= 1279) {
      const fallback = page.locator("#site-nav-fallback");
      await expect(fallback, `${width}px no-JavaScript menu`).toBeVisible();
      if (!(await fallback.getAttribute("open"))) await fallback.locator("summary").click();
      for (const route of primaryRoutes) {
        const link = fallback.locator(`a[href$="${route}"]`);
        await expect(link, `${width}px ${route} fallback link`).toBeVisible();
        expect(await link.evaluate((element) => new URL(element.href).pathname)).toBe(route);
      }
      await fallback.locator("summary").click();
    } else {
      for (const route of primaryRoutes) {
        const link = page.locator(`#site-nav .visible-links a[href$="${route}"]`);
        await expect(link, `${width}px ${route} inline link`).toBeVisible();
      }
    }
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
    let frames = 0;
    const sample = () => {
      if (document.documentElement) {
        window.__backgroundFrames.push({
          root: getComputedStyle(document.documentElement).backgroundColor,
          body: document.body ? getComputedStyle(document.body).backgroundColor : "unavailable",
          theme: document.documentElement.getAttribute("data-theme")
        });
      }
      frames += 1;
      if (frames < 20) requestAnimationFrame(sample);
    };
    requestAnimationFrame(sample);
  });
  await page.route("**/assets/css/main.css*", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 300));
    await route.continue();
  });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#202a30");
  const navMenu = page.locator("#site-nav-toggle");
  if (await navMenu.isVisible()) {
    await navMenu.click();
    const mobileLinks = page.locator("#site-nav-mobile-links");
    await mobileLinks.locator('a[href$="/talks/"]').click();
  } else {
    await page.locator('#site-nav .visible-links a[href$="/talks/"]').click();
  }
  await expect(page).toHaveURL(/\/talks\/$/);
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#202a30");
  await page.waitForTimeout(400);
  const frames = await page.evaluate(() => window.__backgroundFrames || []);
  expect(frames.length).toBeGreaterThan(0);
  expect(frames.every((frame) => frame.theme === "dark" && frame.root === "rgb(32, 42, 48)" && frame.body === "rgb(32, 42, 48)"), JSON.stringify(frames)).toBe(true);
});

test("first paint keeps masthead geometry and control states stable with cold and warm assets", async ({ browser }, testInfo) => {
  test.setTimeout(120000);
  for (const width of [402, 1180]) {
    for (const theme of ["light", "dark"]) {
      for (const collapsed of [false, true]) {
        const context = await browser.newContext({
          viewport: { width, height: 874 },
          deviceScaleFactor: testInfo.project.name === "webkit-iphone17" ? 3 : 1,
          isMobile: testInfo.project.name === "webkit-iphone17",
          hasTouch: testInfo.project.name === "webkit-iphone17"
        });
        await context.addInitScript(({ selectedTheme, sidebarCollapsed }) => {
          try {
            localStorage.setItem("theme", selectedTheme);
            localStorage.setItem("profile-sidebar-collapsed", String(sidebarCollapsed));
          } catch (error) { /* The first-paint assertions also cover unavailable storage through a separate test. */ }
          window.__firstPaintFrames = [];
          const sample = () => {
            const masthead = document.querySelector(".masthead");
            const main = document.querySelector("#main");
            const themeButton = document.querySelector("#theme-toggle button");
            const menuButton = document.querySelector("#site-nav-toggle");
            const stylesheetReady = [...document.styleSheets].some((sheet) => sheet.href?.includes("/assets/css/main.css"));
            if (stylesheetReady && masthead && main && themeButton && menuButton) {
              const mastheadRect = masthead.getBoundingClientRect();
              const mainRect = main.getBoundingClientRect();
              const profileRect = document.querySelector("#profile-sidebar")?.getBoundingClientRect();
              const footerRect = document.querySelector(".page__footer")?.getBoundingClientRect();
              const controlRect = (selector) => {
                const rect = document.querySelector(selector)?.getBoundingClientRect();
                return rect ? [rect.x, rect.y, rect.width, rect.height].map((value) => Math.round(value * 100) / 100) : null;
              };
              const dark = document.documentElement.getAttribute("data-theme") === "dark";
              const menuLinks = document.querySelector("#site-nav-mobile-links");
              const jsResource = performance.getEntriesByType("resource").find((entry) => entry.name.includes("/assets/js/main.min.js"));
              window.__firstPaintFrames.push({
                time: Math.round(performance.now()),
                stylesheetReady,
                jsLoaded: Boolean(jsResource && jsResource.responseEnd > 0),
                bodyPadding: parseFloat(getComputedStyle(document.body).paddingTop),
                bodyFont: getComputedStyle(document.body).fontFamily,
                bodyLineHeight: getComputedStyle(document.body).lineHeight,
                mastheadHeight: mastheadRect.height,
                mastheadBottom: mastheadRect.bottom,
                mainTop: mainRect.top,
                theme: dark ? "dark" : "light",
                themePressed: themeButton.getAttribute("aria-pressed"),
                themeLabel: themeButton.getAttribute("aria-label"),
                sunDisplay: getComputedStyle(document.querySelector("#theme-icon-sun")).display,
                moonDisplay: getComputedStyle(document.querySelector("#theme-icon-moon")).display,
                profileExpanded: document.querySelector("#profile-sidebar-toggle button")?.getAttribute("aria-expanded"),
                menuDisplay: getComputedStyle(menuButton).display,
                menuExpanded: menuButton.getAttribute("aria-expanded"),
                mobileMenuHidden: menuLinks.classList.contains("hidden"),
                mobileMenuLinkCount: menuLinks.querySelectorAll("a").length,
                visibleHeaderItems: [...document.querySelectorAll("#site-nav .visible-links > li")]
                  .filter((item) => getComputedStyle(item).display !== "none").length,
                menuButtonRect: controlRect("#site-nav-toggle"),
                profileButtonRect: controlRect("#profile-sidebar-toggle button"),
                themeButtonRect: controlRect("#theme-toggle button"),
                profileRect: profileRect ? [profileRect.x, profileRect.y, profileRect.width, profileRect.height] : null,
                profileImageRect: controlRect("#profile-sidebar .author__avatar img"),
                profileIcons: [...document.querySelectorAll("#profile-sidebar .profile-social-icon")].map((icon) => {
                  const rect = icon.getBoundingClientRect();
                  const parent = icon.parentElement.getBoundingClientRect();
                  const style = getComputedStyle(icon);
                  const listStyle = getComputedStyle(icon.closest(".author__urls"));
                  return { rect: [rect.x, rect.y, rect.width, rect.height].map((v) => Math.round(v * 100) / 100), parent: [parent.x, parent.y, parent.width, parent.height].map((v) => Math.round(v * 100) / 100), expectedVisible: !document.documentElement.classList.contains("profile-sidebar-collapsed") && listStyle.visibility === "visible" && listStyle.display !== "none", visible: rect.width > 0 && rect.height > 0 && style.visibility === "visible" && style.fill !== "none" && !!icon.querySelector("path") };
                }),
                footerRect: footerRect ? [footerRect.x, footerRect.y, footerRect.width, footerRect.height] : null,
                footerIconRects: [...document.querySelectorAll(".page__footer-follow .footer-social-icon")].map((icon) => {
                  const rect = icon.getBoundingClientRect();
                  return [rect.x, rect.y, rect.width, rect.height].map((value) => Math.round(value * 100) / 100);
                }),
                initialAnimationNames: [".masthead", "#main", "#profile-sidebar", ".page__footer"].map((selector) => getComputedStyle(document.querySelector(selector)).animationName)
              });
            }
            if (window.__firstPaintFrames.length < 100) requestAnimationFrame(sample);
          };
          requestAnimationFrame(sample);
        }, { selectedTheme: theme, sidebarCollapsed: collapsed });

        const page = await context.newPage();
        const delayMainStyles = async (route) => {
          await new Promise((resolve) => setTimeout(resolve, 350));
          await route.continue();
        };
        const delayMainScript = async (route) => {
          await new Promise((resolve) => setTimeout(resolve, 900));
          await route.continue();
        };
        const delayIconFont = async (route) => {
          await new Promise((resolve) => setTimeout(resolve, 700));
          await route.continue();
        };
        await page.route("**/assets/css/main.css*", delayMainStyles);
        await page.route("**/assets/js/main.min.js*", delayMainScript);
        await page.route("**/assets/webfonts/*", delayIconFont);

        await page.goto("/", { waitUntil: "load" });
        await page.waitForFunction(() => window.__firstPaintFrames?.length >= 60);
        const coldFrames = await page.evaluate(() => window.__firstPaintFrames);
        const preScriptFrames = coldFrames.filter((frame) => !frame.jsLoaded);
        expect(preScriptFrames.length, `${width}px ${theme} sidebar=${collapsed}: cold pre-script frames`).toBeGreaterThan(0);

        await page.unroute("**/assets/css/main.css*", delayMainStyles);
        await page.unroute("**/assets/js/main.min.js*", delayMainScript);
        await page.unroute("**/assets/webfonts/*", delayIconFont);
        // Prime the same deployment-versioned assets in this browser context,
        // then capture a second navigation with the ordinary warm HTTP cache.
        await page.goto("/talks/", { waitUntil: "load" });
        await page.goto("/teaching/", { waitUntil: "load" });
        await page.goto("/", { waitUntil: "load" });
        await page.waitForFunction(() => window.__firstPaintFrames?.length >= 60);
        const warmFrames = await page.evaluate(() => window.__firstPaintFrames);

        for (const [cacheState, frames] of [["cold", coldFrames], ["warm", warmFrames]]) {
          expect(frames.length, `${cacheState} ${width}px ${theme} sidebar=${collapsed} frames`).toBeGreaterThanOrEqual(60);
          const first = frames[0];
          for (const frame of frames) {
            expect(Math.abs(frame.bodyPadding - frame.mastheadHeight), `${cacheState} reserved masthead height`).toBeLessThanOrEqual(0.5);
            expect(Math.abs(frame.mainTop - first.mainTop), `${cacheState} main top shift`).toBeLessThanOrEqual(0.5);
            expect(frame.theme, `${cacheState} initialized theme`).toBe(theme);
            expect(frame.themePressed, `${cacheState} theme button state`).toBe(theme === "dark" ? "true" : "false");
            expect(frame.themeLabel, `${cacheState} theme button label`).toBe(theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
            expect(frame.sunDisplay, `${cacheState} sun glyph`).toBe(theme === "dark" ? "none" : "block");
            expect(frame.moonDisplay, `${cacheState} moon glyph`).toBe(theme === "dark" ? "block" : "none");
            expect(frame.profileExpanded, `${cacheState} restored profile control`).toBe(collapsed ? "false" : "true");
            expect(frame.bodyFont, `${cacheState} sans-serif body token`).toContain("sans-serif");
            expect(frame.bodyFont, `${cacheState} body font is not the serif fallback`).not.toContain("Times New Roman");
            expect(frame.bodyLineHeight, `${cacheState} restored line-height`).toBe(width < 768 ? "24px" : "27px");
            expect(frame.profileIcons.length).toBeGreaterThan(0);
            for (const icon of frame.profileIcons) {
              if (icon.expectedVisible) expect(icon.visible, `${cacheState} icon remains visible`).toBe(true);
            }
            expect(frame.initialAnimationNames, `${cacheState} has no page-load entrance animations`).toEqual(["none", "none", "none", "none"]);
            expect(frame.menuExpanded, `${cacheState} menu starts closed`).toBe("false");
            if (width <= 600) {
              expect(frame.menuDisplay, `${cacheState} mobile hamburger`).not.toBe("none");
              expect(frame.mobileMenuHidden, `${cacheState} mobile menu starts closed`).toBe(true);
              expect(frame.mobileMenuLinkCount, `${cacheState} mobile destinations exist before JS`).toBe(mobileNavigationCount);
              expect(frame.visibleHeaderItems, `${cacheState} header keeps only the site label visible`).toBe(1);
            }
          }
          const geometry = (frame) => [frame.mastheadHeight, frame.mastheadBottom, frame.mainTop, frame.menuButtonRect, frame.profileButtonRect, frame.themeButtonRect, frame.profileRect, frame.profileImageRect, frame.profileIcons, frame.footerRect, frame.footerIconRects];
          expect(frames.map(geometry), `${cacheState} ${width}px masthead controls remain stationary`).toEqual(Array(frames.length).fill(geometry(first)));
        }

        await context.close();
      }
    }
  }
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
    const hiddenLink = page.locator(`#site-nav-mobile-links a[href$="${route}"]`);
    const visibleLink = page.locator(`#site-nav .visible-links a[href$="${route}"]`);
    const reachable = (await hiddenLink.count()) > 0 ? hiddenLink : visibleLink;
    await expect(reachable, `${route} reachable from mobile navigation`).toBeVisible();
  }
  await page.locator('#site-nav-mobile-links a[href$="/talks/"]').click();
  await expect(page).toHaveURL(/\/talks\/$/);
  await expect(menuButton).toHaveAttribute("aria-expanded", "false");
});

test("navigation destinations stay reachable through page changes, resize, zoom, orientation, and history", async ({ page }) => {
  const compactWidths = [320, 375, 768, 925, 1024, 1180, 1279];
  const inlineWidths = [1280, 1440, 1920];
  const checkDestinations = async (width) => {
    const menu = page.locator("#site-nav-toggle");
    if (width <= 1279) {
      await expect(menu, `${width}px navigation toggle`).toBeVisible();
      await menu.click();
      const links = page.locator("#site-nav-mobile-links a");
      await expect(links).toHaveCount(mobileNavigationCount);
      for (const route of primaryRoutes) {
        const link = page.locator(`#site-nav-mobile-links a[href$="${route}"]`);
        await expect(link, `${width}px ${route} link`).toBeVisible();
        expect(await link.evaluate((element) => new URL(element.href).pathname)).toBe(route);
      }
      await menu.click();
      await expect(page.locator("#site-nav-mobile-links")).toBeHidden();
    } else {
      await expect(menu, `${width}px inline navigation`).toBeHidden();
      for (const route of primaryRoutes) {
        await expect(page.locator(`#site-nav .visible-links a[href$="${route}"]`), `${width}px ${route} inline link`).toBeVisible();
      }
    }
  };

  for (const width of [...compactWidths, ...inlineWidths]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    await checkDestinations(width);
  }

  for (const width of [375, 1024, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    for (const route of ["/talks/", "/teaching/", "/portfolio/", "/coursework/", "/cv/"]) {
      if (width <= 1279) await page.locator("#site-nav-toggle").click();
      const selector = width <= 1279 ? "#site-nav-mobile-links" : "#site-nav .visible-links";
      await page.locator(`${selector} a[href$="${route}"]`).click();
      await expect(page).toHaveURL(new RegExp(`${route.replaceAll("/", "\\/")}$`));
      await checkDestinations(width);
    }

    // Browser zoom shortcuts and a portrait/landscape viewport swap must leave
    // all links reachable through the layout selected by the effective width.
    await page.keyboard.press("Control+Shift+Equal");
    await checkDestinations(await page.evaluate(() => window.innerWidth));
    await page.keyboard.press("Control+Digit0");
    await page.setViewportSize({ width: 900, height: width });
    await checkDestinations(900);
    await page.setViewportSize({ width, height: 900 });
    await page.goBack();
    await checkDestinations(width);
    await page.goForward();
    await checkDestinations(width);
  }
});

test("1280px primary navigation fits on one row with every active destination", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  const layout = await page.locator("#site-nav").evaluate((nav) => {
    const list = nav.querySelector(".visible-links");
    const items = [...list.children];
    const rects = items.map((item) => item.getBoundingClientRect());
    const toggle = nav.querySelector("#site-nav-toggle");
    const toggleStyle = getComputedStyle(toggle);
    return {
      compact: nav.classList.contains("greedy-nav--compact"),
      itemCount: items.length,
      rows: [...new Set(rects.map((rect) => (rect.top + rect.height / 2).toFixed(2)))],
      listClientWidth: list.clientWidth,
      listScrollWidth: list.scrollWidth,
      lastItemRight: rects.at(-1).right,
      listRight: list.getBoundingClientRect().right,
      menuToggleDisplay: toggleStyle.display,
      menuToggleVisibility: toggleStyle.visibility,
    };
  });
  expect(layout.compact).toBe(false);
  expect(layout.itemCount).toBe(primaryRoutes.length + 1);
  expect(layout.rows).toHaveLength(1);
  expect(layout.listScrollWidth).toBeLessThanOrEqual(layout.listClientWidth);
  expect(layout.lastItemRight).toBeLessThanOrEqual(layout.listRight);
  expect(layout.menuToggleDisplay).toBe("none");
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
  await expect(page.locator("[data-course-card]")).toHaveCount(totalCourseCount);
  for (const [status, count] of Object.entries(sourceManifest.coursework.by_status)) {
    await expect(page.locator(`[data-course-card][data-status="${status}"]`)).toHaveCount(count);
  }
  await page.locator("#course-level-filter").selectOption("graduate");
  await expect(page.locator("#course-filter-result")).toHaveText(`Showing ${graduateCourseCount} of ${totalCourseCount} courses and studies.`);
  await expect(page.locator('[data-course-card][data-level="graduate"]')).toHaveCount(graduateCourseCount);
  await expect(page.locator('[data-course-card][data-level="graduate"]:visible')).toHaveCount(graduateCourseCount);
  await page.locator("#course-filters button[type=reset]").click();
  await expect(page.locator("#course-filter-result")).toHaveText(`Showing ${totalCourseCount} of ${totalCourseCount} courses and studies.`);
  await expect(page.locator("[data-course-card]:visible")).toHaveCount(totalCourseCount);
});

test("primary navigation selection, hover, focus, and mobile keyboard states are consistent", async ({ page }) => {
  for (const theme of ["light", "dark"]) {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/");
    await page.evaluate((value) => localStorage.setItem("theme", value), theme);

    const selectedIndicators = [];
    for (const route of ["/", "/coursework/"]) {
      await page.goto(route);
      const selected = page.locator("#site-nav .visible-links a[aria-current=page]");
      await expect(selected).toHaveCount(1);
      const selectedStyle = await selected.evaluate((element) => {
        const indicator = getComputedStyle(element, "::before");
        return { transform: indicator.transform, height: indicator.height, background: indicator.backgroundColor };
      });
      expect(selectedStyle.transform).not.toBe("matrix(0, 0, 0, 1, 0, 0)");
      expect(parseFloat(selectedStyle.height)).toBeGreaterThan(0);
      selectedIndicators.push(selectedStyle);

      const inactive = page.locator("#site-nav .visible-links a[href='/coursework/']").filter({ hasNot: page.locator("[aria-current=page]") });
      if (route === "/") {
        await page.mouse.move(1439, 899);
        const inactiveTransform = "matrix(0, 0, 0, 1, 0, 0)";
        await expect.poll(() => inactive.evaluate((element) => getComputedStyle(element, "::before").transform)).toBe(inactiveTransform);
        await inactive.hover();
        await expect.poll(() => inactive.evaluate((element) => getComputedStyle(element, "::before").transform)).not.toBe(inactiveTransform);
      }

      await page.evaluate(() => document.activeElement.blur());
      let selectedByKeyboard = false;
      for (let index = 0; index < 16; index += 1) {
        await page.keyboard.press("Tab");
        if (await selected.evaluate((element) => element === document.activeElement)) {
          selectedByKeyboard = true;
          break;
        }
      }
      expect(selectedByKeyboard).toBe(true);
      const focus = await selected.evaluate((element) => getComputedStyle(element).outlineStyle);
      expect(focus).not.toBe("none");
    }
    expect(selectedIndicators[0]).toEqual(selectedIndicators[1]);

    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/");
    const menu = page.locator("#site-nav-toggle");
    await menu.focus();
    await page.keyboard.press("Enter");
    await expect(menu).toHaveAttribute("aria-expanded", "true");
    const mobileCoursework = page.locator("#site-nav-mobile-links a[href='/coursework/']");
    await mobileCoursework.focus();
    await page.keyboard.press("Enter");
    await expect(page).toHaveURL(/\/coursework\/$/);
    await expect(page.locator("#site-nav-mobile-links a[aria-current=page]")).toHaveCount(1);
    await expect(page.locator("#site-nav-mobile-links a[aria-current=page]")).toHaveText("Coursework");
  }
});

test("home highlights and CV and profile separators remain distinguishable", async ({ browser }) => {
  for (const theme of ["light", "dark"]) {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    await context.addInitScript((value) => localStorage.setItem("theme", value), theme);
    const page = await context.newPage();
    await page.goto("/");
    const highlights = page.locator(".academic-highlight-list > li");
    expect(await highlights.count()).toBeGreaterThan(1);
    for (const item of await highlights.all()) {
      const colors = await item.evaluate((element) => {
        const style = getComputedStyle(element);
        return [style.backgroundColor, style.borderTopColor, getComputedStyle(document.body).backgroundColor, style.borderTopWidth];
      });
      expect(colors[0]).not.toBe(colors[2]);
      expect(colors[1]).not.toBe(colors[0]);
      expect(parseFloat(colors[3])).toBeGreaterThan(0);
    }
    const sidebar = await page.locator(".profile-sidebar").evaluate((element) => {
      const style = getComputedStyle(element);
      return [style.borderTopColor, style.backgroundColor, style.borderTopWidth];
    });
    expect(sidebar[0]).not.toBe(sidebar[1]);
    expect(parseFloat(sidebar[2])).toBeGreaterThan(0);
    await page.goto("/cv/");
    const separator = await page.locator(".academic-cv-entry").first().evaluate((element) => {
      const style = getComputedStyle(element);
      return [style.borderBottomColor, getComputedStyle(document.body).backgroundColor, style.borderBottomWidth];
    });
    expect(separator[0]).not.toBe(separator[1]);
    expect(parseFloat(separator[2])).toBeGreaterThan(0);
    await context.close();
  }
});

test("course category disclosures work with filters and keyboard", async ({ page }) => {
  await page.goto("/coursework/");
  const group = page.locator("[data-course-group]").filter({ has: page.getByRole("heading", { name: /Lower-Division Mathematics/ }) });
  const details = group.locator("details.course-group__disclosure");
  await expect(details).toHaveJSProperty("open", true);
  await details.locator("summary").focus();
  await page.keyboard.press("Enter");
  await expect(details).toHaveJSProperty("open", false);
  await expect(group.locator("[data-course-group-count]")).toBeVisible();
  await page.locator("#course-level-filter").selectOption("graduate");
  await expect(group).toBeHidden();
  await page.locator("#course-filters button[type=reset]").click();
  await expect(group).toBeVisible();
  await expect(details).toHaveJSProperty("open", false);
  await details.locator("summary").click();
  await expect(details).toHaveJSProperty("open", true);
  const stem = page.locator("[data-course-group]").filter({ has: page.getByRole("heading", { name: /STEM Education/ }) }).locator("details.course-group__disclosure");
  await expect(stem).toHaveJSProperty("open", true);
  await stem.locator(":scope > summary").click();
  await expect(stem).toHaveJSProperty("open", false);
});

test("course disclosures remain usable without JavaScript", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto("/coursework/");
  const details = page.locator("details.course-group__disclosure").first();
  await expect(details).toHaveAttribute("open", "");
  await details.locator("summary").click();
  await expect(details).not.toHaveAttribute("open", "");
  await details.locator("summary").click();
  await expect(details.locator("[data-course-card]").first()).toBeVisible();
  await context.close();
});

test("course groups remain compact and follow reading order", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/coursework/");
  const disclosure = page.locator("details.course-group__disclosure").first();
  await disclosure.locator(":scope > summary").click();
  const rects = await page.locator("[data-course-group]").evaluateAll((groups) => groups.map((group) => {
    const rect = group.getBoundingClientRect();
    return { x: rect.x, y: rect.y, bottom: rect.bottom, height: rect.height };
  }));
  expect(rects[2].height).toBeLessThan(100);
  expect(rects[4].height).toBeLessThan(rects[3].height);
  expect(rects[5].height).toBeLessThan(rects[3].height);
  for (let i = 1; i < rects.length; i += 1) {
    if (Math.abs(rects[i].x - rects[i - 1].x) < 2) {
      expect(rects[i].y - rects[i - 1].bottom).toBeGreaterThanOrEqual(0);
      expect(rects[i].y - rects[i - 1].bottom).toBeLessThan(40);
    } else {
      expect(rects[i].x).toBeGreaterThan(rects[i - 1].x);
    }
  }
});

test("theme surfaces and coursework header remain distinguishable and use available width", async ({ browser }) => {
  for (const theme of ["light", "dark"]) {
    for (const width of [390, 768, 1024, 1180, 1440]) {
      const sidebarStates = width >= 925 ? [false, true] : [false];
      for (const collapsed of sidebarStates) {
        const context = await browser.newContext({ viewport: { width, height: 950 } });
        await context.addInitScript(({ selectedTheme, sidebarCollapsed }) => {
          localStorage.setItem("theme", selectedTheme);
          localStorage.setItem("profile-sidebar-collapsed", String(sidebarCollapsed));
        }, { selectedTheme: theme, sidebarCollapsed: collapsed });
        const page = await context.newPage();
        await page.goto("/coursework/");
        await expect(page.locator("#coursework-page-title")).toHaveText("Coursework");
        const result = await page.evaluate(() => {
          const header = document.querySelector(".academic-page-header--controls");
          const copy = header.querySelector(".academic-page-header__copy").getBoundingClientRect();
          const actions = header.querySelector(".academic-page-header__actions").getBoundingClientRect();
          const containerWidth = header.closest(".academic-collection").getBoundingClientRect().width;
          const rootSize = parseFloat(getComputedStyle(document.documentElement).fontSize);
          const colors = [
            getComputedStyle(document.body).backgroundColor,
            getComputedStyle(document.querySelector(".course-group")).backgroundColor,
            getComputedStyle(document.querySelector(".course-row")).backgroundColor,
            getComputedStyle(document.querySelector("#course-level-filter")).backgroundColor
          ];
          return { copy: { x: copy.x, y: copy.y, right: copy.right, bottom: copy.bottom }, actions: { x: actions.x, y: actions.y }, containerWidth, rootSize, colors };
        });
        const expectedPair = result.containerWidth >= 48 * result.rootSize;
        if (expectedPair) {
          expect(result.copy.y, `${theme}, ${width}px, sidebar collapsed=${collapsed}`).toBe(result.actions.y);
          expect(result.copy.right).toBeLessThanOrEqual(result.actions.x);
        } else {
          expect(result.copy.bottom).toBeLessThanOrEqual(result.actions.y);
        }
        expect(new Set(result.colors).size, `${theme} surfaces at ${width}px`).toBe(4);
        await context.close();
      }
    }
  }
  const page = await browser.newPage();
  await page.goto("/");
  await expect(page.locator(".academic-home__title")).toHaveText("Mathematics and STEM Education");
});

test("coursework schedule metadata and expandable course details render accessibly", async ({ page }) => {
  const schedule = "https://classes.berkeley.edu/content/2027-spring-history-100b-002-lec-002";

  for (const width of [375, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/coursework/");
    const course = page.locator("[data-course-card]").filter({ hasText: "HIST 100ST" });

    await expect(course.locator(".course-row__title a")).toHaveAttribute("href", schedule);
    await expect(course.locator(".course-row__subtitle")).toHaveText("The Emergence of Modern Medicine in Europe");
    await expect(course.locator(".course-row__details")).toContainText("Monica Libell");
    await expect(course.locator(".course-row__details")).toContainText("LEC 002");
    await expect(course.locator(".course-row__note")).toHaveText("Shared lectures with HISTORY 100B, with a separate CalTeach discussion section.");
    await expect(course.locator(".course-row__link").first()).toHaveText("Official Course Listing");
    await expect(course.locator(".course-row__title")).toContainText("Special Topics in European History (CalTeach)");
    await expect(course.locator(".course-row__details")).toContainText("Spring 2027");

    const description = course.locator("details").filter({ has: page.locator("summary", { hasText: "Course details" }) });
    await expect(description).toHaveCount(1);
    await expect(description).not.toHaveJSProperty("open", true);
    await description.locator("summary").click();
    await expect(description).toHaveJSProperty("open", true);
    await expect(description).toContainText("medicine has been defined, practiced, and developed");

    const biography = course.locator("details").filter({ has: page.locator("summary", { hasText: "Instructor biography" }) });
    await expect(biography).toHaveCount(0);
    await expect(page.getByText("Monica Libell earned her PhD", { exact: false })).toHaveCount(0);
    const widths = await page.evaluate(() => ({ viewport: innerWidth, document: document.documentElement.scrollWidth }));
    expect(widths.document, `course detail layout at ${width}px`).toBeLessThanOrEqual(widths.viewport);
  }

  await page.goto("/cv/");
  await expect(page.getByText("Monica Libell earned her PhD", { exact: false })).toHaveCount(0);
});

test("completed courses and their lecture notes link to each other by course and term", async ({ page }) => {
  const pairs = [
    ["MATH H104", "Fall 2026", "/mathematical-notes/math-h104/"],
    ["MATH H113", "Fall 2026", "/mathematical-notes/math-h113/"],
    ["MATH 125A", "Fall 2026", "/mathematical-notes/math-125a/"],
    ["MATH 128A", "Summer 2026", "/mathematical-notes/math-128a/"]
  ];
  const anchorFor = (code, term) => `coursework-${code.toLowerCase().replaceAll(" ", "-")}-${term.toLowerCase().replaceAll(" ", "-")}`;

  await page.goto("/coursework/");
  const duplicateIds = await page.locator("[id]").evaluateAll((elements) => {
    const ids = elements.map((element) => element.id);
    return ids.filter((id, index) => ids.indexOf(id) !== index);
  });
  expect(duplicateIds).toEqual([]);

  for (const [code, term, notesPath] of pairs) {
    await page.goto("/coursework/");
    const anchor = anchorFor(code, term);
    const card = page.locator(`#${anchor}`);
    await expect(card).toHaveCount(1);
    await expect(card).toHaveAttribute("data-status", "completed");
    await expect(card.locator(".course-row__details")).toContainText(term);
    await expect(card.getByRole("link", { name: "Lecture notes", exact: true })).toHaveAttribute("href", notesPath);

    await page.goto(notesPath);
    await expect(page.getByRole("link", { name: "Related coursework", exact: true })).toHaveAttribute("href", `/coursework/#${anchor}`);
  }
});

test("coursework and notes cross-links work without JavaScript", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  const pairs = [
    ["coursework-math-h104-fall-2026", "/mathematical-notes/math-h104/"],
    ["coursework-math-h113-fall-2026", "/mathematical-notes/math-h113/"],
    ["coursework-math-125a-fall-2026", "/mathematical-notes/math-125a/"],
    ["coursework-math-128a-summer-2026", "/mathematical-notes/math-128a/"]
  ];
  for (const [anchor, notesPath] of pairs) {
    await page.goto("/coursework/");
    const lectureNotes = page.locator(`#${anchor}`).getByRole("link", { name: "Lecture notes", exact: true });
    await expect(lectureNotes).toHaveAttribute("href", notesPath);
    await lectureNotes.click();
    await expect(page).toHaveURL(new RegExp(`${notesPath.replaceAll("/", "\\/")}$`));
    const relatedCoursework = page.getByRole("link", { name: "Related coursework", exact: true });
    await expect(relatedCoursework).toHaveAttribute("href", `/coursework/#${anchor}`);
    await relatedCoursework.click();
    await expect(page).toHaveURL(new RegExp(`\\/coursework\\/#${anchor}$`));
    await expect(page.locator(`#${anchor}`)).toBeVisible();
  }
  await context.close();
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
  await expect(page.locator("#site-nav-mobile-links a").first()).toBeVisible();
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
    footerAnimation: getComputedStyle(document.querySelector(".page__footer")).animationDuration,
    sidebarTransition: getComputedStyle(document.querySelector("#main > .profile-sidebar")).transitionDuration,
    cardTransition: getComputedStyle(document.querySelector(".academic-card-list")).transitionDuration
  }));
  expect(motion.scroll).toBe("auto");
  for (const duration of [motion.mastheadAnimation, motion.contentAnimation, motion.footerAnimation, motion.sidebarTransition, motion.cardTransition]) {
    expect(parseFloat(duration)).toBeLessThanOrEqual(0.00001);
  }
});

test("sidebar and academic grid transitions are short and motion-preference aware", async ({ page }) => {
  await page.setViewportSize({ width: 1180, height: 900 });
  await page.goto("/teaching/");
  const transitionDurations = await page.evaluate(() => ({
    layout: getComputedStyle(document.querySelector("#main")).transitionDuration,
    sidebar: getComputedStyle(document.querySelector("#main > .profile-sidebar")).transitionDuration,
    cards: getComputedStyle(document.querySelector(".teaching-timeline")).transitionDuration
  }));
  for (const duration of Object.values(transitionDurations)) {
    expect(parseFloat(duration), JSON.stringify(transitionDurations)).toBeGreaterThanOrEqual(0.18);
    expect(parseFloat(duration), JSON.stringify(transitionDurations)).toBeLessThanOrEqual(0.22);
  }
  const mainContent = page.locator("#main > .page, #main > .archive").first();
  const contentWidthBefore = await mainContent.evaluate((element) => element.getBoundingClientRect().width);
  await page.locator("#profile-sidebar-toggle button").click();
  await expect(page.locator("html")).toHaveClass(/profile-sidebar-collapsed/);
  await expect(page.locator("#main > .profile-sidebar")).toBeHidden();
  const contentWidthAfter = await mainContent.evaluate((element) => element.getBoundingClientRect().width);
  expect(contentWidthAfter).toBeGreaterThan(contentWidthBefore);
  expect(await page.locator("#main > .profile-sidebar").evaluate((element) => element.getBoundingClientRect().width)).toBeLessThanOrEqual(0.5);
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
