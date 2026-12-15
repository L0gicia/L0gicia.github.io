"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const siteDir = path.join(root, "_site-browser");
const outDir = path.resolve(process.env.PERFORMANCE_DIR || ".artifacts/performance");
const port = Number(process.env.PERFORMANCE_PORT || 4180);
const routes = ["/", "/coursework/", "/cv/"];
const budgets = { htmlBytes: 100_000, firstPartyRequests: 45, firstPartyTransferBytes: 1_500_000, mainJsBytes: 200_000, mainCssBytes: 300_000 };

async function ready(url, child) {
  for (let i = 0; i < 40; i += 1) {
    if (child.exitCode !== null) throw new Error(`Preview server exited with ${child.exitCode}`);
    try { if ((await fetch(url)).ok) return; } catch (_) { /* server start */ }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error("Preview server did not start");
}

async function metrics(page, route, cache) {
  await page.goto(route, { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(1200);
  return page.evaluate(({ route, cache }) => {
    const origin = location.origin;
    const resources = performance.getEntriesByType("resource").filter((entry) => {
      try { return new URL(entry.name).origin === origin; } catch (_) { return false; }
    });
    const navigation = performance.getEntriesByType("navigation")[0];
    const lcp = window.__labLcp || 0;
    const cls = window.__labCls || 0;
    const mainJs = resources.find((item) => new URL(item.name).pathname.endsWith("/assets/js/main.min.js"));
    const mainCss = resources.find((item) => new URL(item.name).pathname.endsWith("/assets/css/main.css"));
    return {
      route, cache,
      htmlBytes: navigation ? navigation.transferSize : 0,
      firstPartyRequests: resources.length,
      firstPartyTransferBytes: resources.reduce((sum, item) => sum + item.transferSize, 0),
      firstPartyEncodedBodyBytes: resources.reduce((sum, item) => sum + item.encodedBodySize, 0),
      mainJsBytes: mainJs ? mainJs.encodedBodySize : 0,
      mainCssBytes: mainCss ? mainCss.encodedBodySize : 0,
      lcpMs: Number(lcp.toFixed(1)),
      cls: Number(cls.toFixed(4))
    };
  }, { route, cache });
}

async function timeInteraction(page, name, action, waitFor) {
  const started = Date.now();
  await action();
  await waitFor();
  return { name, durationMs: Number((Date.now() - started).toFixed(2)) };
}

async function main() {
  if (!fs.existsSync(path.join(siteDir, "index.html"))) throw new Error("Build the browser-test site into _site-browser first");
  fs.mkdirSync(outDir, { recursive: true });
  const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1", "--directory", siteDir], { cwd: root, stdio: "ignore" });
  let browser;
  try {
    const base = `http://127.0.0.1:${port}/`;
    await ready(base, server);
    browser = await chromium.launch();
    const results = [];
    let externalRequestsBlocked = 0;
    for (const route of routes) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
      await context.addInitScript(() => {
        window.__labLcp = 0;
        window.__labCls = 0;
        new PerformanceObserver((list) => {
          for (const entry of list.getEntries()) if (!entry.hadRecentInput) window.__labCls += entry.value;
        }).observe({ type: "layout-shift", buffered: true });
        new PerformanceObserver((list) => {
          for (const entry of list.getEntries()) window.__labLcp = entry.startTime;
        }).observe({ type: "largest-contentful-paint", buffered: true });
      });
      await context.route("**/*", (requestRoute) => {
        const url = new URL(requestRoute.request().url());
        if (url.origin !== new URL(base).origin) {
          externalRequestsBlocked += 1;
          return requestRoute.abort();
        }
        return requestRoute.continue();
      });
      const page = await context.newPage();
      const cold = await metrics(page, route, "cold new browser context");
      const warm = await metrics(page, route, "warm reload in same context");
      results.push(cold, warm);
      if (route === "/") {
        const sidebarButton = page.locator("#profile-sidebar-toggle button");
        const before = await page.evaluate(() => document.documentElement.classList.contains("profile-sidebar-collapsed"));
        const sidebar = await timeInteraction(page, "sidebar toggle", () => sidebarButton.click(), () => page.waitForFunction((wasCollapsed) => document.documentElement.classList.contains("profile-sidebar-collapsed") !== wasCollapsed, before));
        const navigation = await timeInteraction(page, "primary navigation", () => page.locator("#site-nav").getByRole("link", { name: "Coursework", exact: true }).click(), () => page.waitForURL(/\/coursework\/$/));
        const filters = await timeInteraction(page, "coursework filter", () => page.locator("#course-level-filter").selectOption("graduate"), () => page.waitForFunction(() => document.querySelector("#course-filter-result")?.textContent?.includes("1 of 17")));
        results.push({ interactions: [sidebar, navigation, filters] });
      }
      await context.close();
    }
    const rootPage = await fs.promises.readFile(path.join(siteDir, "index.html"));
    const mainJsBytes = fs.statSync(path.join(siteDir, "assets/js/main.min.js")).size;
    const mainCssBytes = fs.statSync(path.join(siteDir, "assets/css/main.css")).size;
    const violations = [];
    for (const sample of results.filter((item) => item.route)) {
      if (sample.htmlBytes > budgets.htmlBytes) violations.push(`${sample.route} HTML ${sample.htmlBytes} exceeds ${budgets.htmlBytes} bytes`);
      if (sample.firstPartyRequests > budgets.firstPartyRequests) violations.push(`${sample.route} ${sample.firstPartyRequests} first-party requests exceeds ${budgets.firstPartyRequests}`);
      if (sample.firstPartyTransferBytes > budgets.firstPartyTransferBytes) violations.push(`${sample.route} transfer ${sample.firstPartyTransferBytes} exceeds ${budgets.firstPartyTransferBytes} bytes`);
    }
    if (rootPage.length > budgets.htmlBytes) violations.push(`homepage artifact HTML ${rootPage.length} exceeds ${budgets.htmlBytes} bytes`);
    if (mainJsBytes > budgets.mainJsBytes) violations.push(`main JS ${mainJsBytes} exceeds ${budgets.mainJsBytes} bytes`);
    if (mainCssBytes > budgets.mainCssBytes) violations.push(`main CSS ${mainCssBytes} exceeds ${budgets.mainCssBytes} bytes`);
    const report = {
      status: violations.length ? "failed stable byte/request budget" : "budgets passed; timing metrics advisory",
      commit: process.env.GITHUB_SHA || "local working tree",
      browser: `Playwright Chromium ${browser.version()}`,
      viewportCssPixels: "1440x900",
      deviceScaleFactor: 1,
      throttling: "none; local HTTP server",
      externalResources: "blocked; count of attempted third-party requests recorded",
      externalRequestsBlocked,
      routes,
      budgets,
      artifactSizes: { homepageHtmlBytes: rootPage.length, mainJsBytes, mainCssBytes },
      results,
      timingGuidance: "LCP and CLS are short lab observations, not guarantees. Interaction durations are synthetic local proxies, not field INP.",
      violations
    };
    fs.writeFileSync(path.join(outDir, "performance.json"), `${JSON.stringify(report, null, 2)}\n`);
    const lines = ["# Local Performance Lab", "", `- Status: ${report.status}`, `- Commit: ${report.commit}`, `- Browser: ${report.browser}`, "- Conditions: 1440×900 CSS px, DPR 1, localhost, no network throttling; third-party requests blocked.", `- Budgets: HTML ≤ ${budgets.htmlBytes} B; same-origin request count ≤ ${budgets.firstPartyRequests}; per-route first-party transfer ≤ ${budgets.firstPartyTransferBytes} B; main JS ≤ ${budgets.mainJsBytes} B; main CSS ≤ ${budgets.mainCssBytes} B.`, `- Artifact sizes: homepage HTML ${rootPage.length} B; main JS ${mainJsBytes} B; main CSS ${mainCssBytes} B.`, `- Blocked third-party requests: ${externalRequestsBlocked}.`, "", "| Route | Cache | Requests | Transfer bytes | LCP ms | CLS |", "|---|---|---:|---:|---:|---:|"];
    for (const row of results.filter((item) => item.route)) lines.push(`| ${row.route} | ${row.cache} | ${row.firstPartyRequests} | ${row.firstPartyTransferBytes} | ${row.lcpMs} | ${row.cls} |`);
    const interactions = results.find((item) => item.interactions)?.interactions || [];
    lines.push("", "## Synthetic interaction proxies", "", ...interactions.map((item) => `- ${item.name}: ${item.durationMs} ms`), "", "LCP/CLS are short-run lab observations; interaction durations are synthetic local proxies, not real-user INP. See performance.json for all cold/warm encoded-byte measures and limitations.");
    fs.writeFileSync(path.join(outDir, "performance.md"), `${lines.join("\n")}\n`);
    console.log(`Performance report saved to ${outDir}; ${violations.length} budget violations; timings remain advisory.`);
    await browser.close();
    if (violations.length) process.exitCode = 1;
  } finally {
    if (browser) await browser.close();
    server.kill("SIGTERM");
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
