"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const siteDir = path.resolve(process.env.PLAYWRIGHT_SITE_DIR || path.join(root, "_site-browser"));
const outDir = path.resolve(process.env.PERFORMANCE_DIR || ".artifacts/performance");
// The browser-test build hard-codes this local origin in _config.browser-tests.yml.
const port = Number(process.env.PERFORMANCE_PORT || 4174);
const candidateURL = `http://127.0.0.1:${port}/`;
const referenceURL = process.env.PERFORMANCE_REFERENCE_URL || "https://l0gicia.github.io/";
const routes = ["/", "/coursework/", "/cv/"];
const repeatRuns = 3;
const budgets = { htmlBytes: 100_000, firstPartyRequests: 45, firstPartyTransferBytes: 1_500_000, mainJsBytes: 200_000, mainCssBytes: 300_000 };
const metricNames = ["htmlBytes", "firstPartyRequests", "firstPartyTransferBytes", "firstPartyEncodedBodyBytes", "mainJsBytes", "mainCssBytes", "lcpMs", "cls"];

async function ready(url, child) {
  for (let i = 0; i < 40; i += 1) {
    if (child.exitCode !== null) throw new Error(`Preview server exited with ${child.exitCode}`);
    try { if ((await fetch(url)).ok) return; } catch (_) { /* server start */ }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error("Preview server did not start");
}

async function stopServer(child) {
  if (child.exitCode !== null || child.signalCode !== null) return;
  await new Promise((resolve) => {
    const timeout = setTimeout(() => child.kill("SIGKILL"), 2000);
    child.once("exit", () => { clearTimeout(timeout); resolve(); });
    child.kill("SIGTERM");
  });
}

async function metrics(page, baseURL, route, cache, site, repeat) {
  await page.goto(new URL(route, baseURL).toString(), { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(1200);
  const sample = await page.evaluate(({ route, cache, site, repeat, origin }) => {
    const resources = performance.getEntriesByType("resource").filter((entry) => {
      try { return new URL(entry.name).origin === origin; } catch (_) { return false; }
    });
    const thirdPartyRequestCount = performance.getEntriesByType("resource").filter((entry) => {
      try { return new URL(entry.name).origin !== origin; } catch (_) { return false; }
    }).length;
    const navigation = performance.getEntriesByType("navigation")[0];
    const lcp = window.__labLcp || 0;
    const cls = window.__labCls || 0;
    const mainJs = resources.find((item) => new URL(item.name).pathname.endsWith("/assets/js/main.min.js"));
    const mainCss = resources.find((item) => new URL(item.name).pathname.endsWith("/assets/css/main.css"));
    return {
      site, route, cache, repeat,
      htmlBytes: navigation ? navigation.transferSize : 0,
      firstPartyRequests: resources.length + (navigation ? 1 : 0),
      firstPartyTransferBytes: resources.reduce((sum, item) => sum + item.transferSize, navigation ? navigation.transferSize : 0),
      firstPartyEncodedBodyBytes: resources.reduce((sum, item) => sum + item.encodedBodySize, navigation ? navigation.encodedBodySize : 0),
      mainJsBytes: mainJs ? mainJs.encodedBodySize : 0,
      mainCssBytes: mainCss ? mainCss.encodedBodySize : 0,
      assetVersion: mainCss ? new URL(mainCss.name).searchParams.get("v") : null,
      resourceCacheEvidence: resources.map((item) => ({ path: new URL(item.name).pathname, transferSize: item.transferSize, encodedBodySize: item.encodedBodySize, cacheLikely: item.transferSize === 0 && item.encodedBodySize > 0 })),
      thirdPartyRequestCount,
      lcpMs: Number(lcp.toFixed(1)),
      cls: Number(cls.toFixed(4))
    };
  }, { route, cache, site, repeat, origin: new URL(baseURL).origin });
  return sample;
}

async function timeInteraction(page, site, repeat, name, action, waitFor) {
  const started = Date.now();
  await action();
  await waitFor();
  return { site, repeat, name, durationMs: Number((Date.now() - started).toFixed(2)) };
}

async function measureSite(browser, site, baseURL, interactions, externalRequests) {
  const results = [];
  for (const route of routes) {
    for (let repeat = 1; repeat <= repeatRuns; repeat += 1) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, ignoreHTTPSErrors: true });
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
      // Do not install Playwright routing here: routing disables Chromium's
      // HTTP cache and invalidates the warm-reload comparison. Collect actual
      // third-party resource entries for report context instead.
      const page = await context.newPage();
      const coldSample = await metrics(page, baseURL, route, "cold new browser context", site, repeat);
      results.push(coldSample);
      externalRequests[site] += coldSample.thirdPartyRequestCount || 0;
      const warmSample = await metrics(page, baseURL, route, "warm reload in same context", site, repeat);
      results.push(warmSample);
      externalRequests[site] += warmSample.thirdPartyRequestCount || 0;
      if (route === "/") {
        const before = await page.evaluate(() => document.documentElement.classList.contains("profile-sidebar-collapsed"));
        interactions.push(await timeInteraction(page, site, repeat, "sidebar toggle", () => page.locator("#profile-sidebar-toggle button").click(), () => page.waitForFunction((wasCollapsed) => document.documentElement.classList.contains("profile-sidebar-collapsed") !== wasCollapsed, before)));
        interactions.push(await timeInteraction(page, site, repeat, "primary navigation", () => page.locator("#site-nav").getByRole("link", { name: "Coursework", exact: true }).click(), () => page.waitForURL(/\/coursework\/$/)));
        interactions.push(await timeInteraction(page, site, repeat, "coursework filter", () => page.locator("#course-level-filter").selectOption("graduate"), () => page.waitForFunction(() => document.querySelector("#course-filter-result")?.textContent?.includes("of "))));
      }
      await context.close();
    }
  }
  return results;
}

function median(values) {
  const sorted = [...values].sort((left, right) => left - right);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

function summarizeSamples(samples, keyNames, metricKeys = metricNames) {
  const groups = new Map();
  for (const sample of samples) {
    const key = keyNames.map((name) => sample[name]).join("\u0000");
    if (!groups.has(key)) groups.set(key, { keys: keyNames.map((name) => sample[name]), samples: [] });
    groups.get(key).samples.push(sample);
  }
  return [...groups.values()].map((group) => {
    const summary = Object.fromEntries(keyNames.map((name, index) => [name, group.keys[index]]));
    summary.runs = group.samples.length;
    for (const metric of metricKeys) {
      const values = group.samples.map((sample) => Number(sample[metric]));
      summary[metric] = { min: Math.min(...values), median: median(values), max: Math.max(...values) };
    }
    return summary;
  });
}

function compareSummaries(summaries) {
  const reference = new Map(summaries
    .filter((item) => item.site === "deployed master reference")
    .map((item) => [`${item.route}\u0000${item.cache}`, item]));
  return summaries
    .filter((item) => item.site === "current built candidate")
    .map((candidate) => {
      const baseline = reference.get(`${candidate.route}\u0000${candidate.cache}`);
      const comparison = { route: candidate.route, cache: candidate.cache };
      for (const metric of ["firstPartyRequests", "firstPartyTransferBytes", "lcpMs", "cls"]) {
        const before = baseline[metric].median;
        const after = candidate[metric].median;
        comparison[metric] = {
          referenceMedian: before,
          candidateMedian: after,
          change: Number((after - before).toFixed(2)),
          changePercent: before ? Number((((after - before) / before) * 100).toFixed(2)) : null
        };
      }
      return comparison;
    });
}

function formatRange(metric) {
  return `${metric.median} [${metric.min}–${metric.max}]`;
}

async function main() {
  if (!fs.existsSync(path.join(siteDir, "index.html"))) throw new Error("Build the browser-test site into _site-browser first");
  fs.mkdirSync(outDir, { recursive: true });
  const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1", "--directory", siteDir], { cwd: root, stdio: "ignore" });
  let browser;
  try {
    await ready(candidateURL, server);
    browser = await chromium.launch();
    const results = [];
    const interactions = [];
    const externalRequestsBlocked = { "deployed master reference": 0, "current built candidate": 0 };
    results.push(...await measureSite(browser, "deployed master reference", referenceURL, interactions, externalRequestsBlocked));
    results.push(...await measureSite(browser, "current built candidate", candidateURL, interactions, externalRequestsBlocked));

    const rootPage = await fs.promises.readFile(path.join(siteDir, "index.html"));
    const mainJsBytes = fs.statSync(path.join(siteDir, "assets/js/main.min.js")).size;
    const mainCssBytes = fs.statSync(path.join(siteDir, "assets/css/main.css")).size;
    const violations = [];
    for (const sample of results.filter((item) => item.site === "current built candidate" && item.cache === "cold new browser context")) {
      if (sample.htmlBytes > budgets.htmlBytes) violations.push(`${sample.route} HTML ${sample.htmlBytes} exceeds ${budgets.htmlBytes} bytes`);
      if (sample.firstPartyRequests > budgets.firstPartyRequests) violations.push(`${sample.route} ${sample.firstPartyRequests} first-party requests exceeds ${budgets.firstPartyRequests}`);
      if (sample.firstPartyTransferBytes > budgets.firstPartyTransferBytes) violations.push(`${sample.route} transfer ${sample.firstPartyTransferBytes} exceeds ${budgets.firstPartyTransferBytes} bytes`);
    }
    if (rootPage.length > budgets.htmlBytes) violations.push(`homepage artifact HTML ${rootPage.length} exceeds ${budgets.htmlBytes} bytes`);
    if (mainJsBytes > budgets.mainJsBytes) violations.push(`main JS ${mainJsBytes} exceeds ${budgets.mainJsBytes} bytes`);
    if (mainCssBytes > budgets.mainCssBytes) violations.push(`main CSS ${mainCssBytes} exceeds ${budgets.mainCssBytes} bytes`);

    const grouped = summarizeSamples(results, ["site", "route", "cache"]);
    const comparisons = compareSummaries(grouped);
    const interactionSummary = summarizeSamples(interactions.map((item) => ({ ...item, route: "/", cache: "synthetic interaction" })), ["site", "route", "cache", "name"], ["durationMs"]);
    const report = {
      status: violations.length ? "failed stable byte/request budget" : "budgets passed; timing metrics advisory",
      commit: process.env.GITHUB_SHA || "local working tree",
      browser: `Playwright Chromium ${browser.version()}`,
      viewportCssPixels: "1440x900",
      deviceScaleFactor: 1,
      throttling: "none; local HTTP server for candidate, public Pages response for reference",
      repeatsPerSiteRouteCache: repeatRuns,
      externalResources: "third-party resources observed but not blocked; cross-origin browser cache policy and availability may affect them",
      externalRequestsObserved: externalRequestsBlocked,
      referenceURL,
      referenceAssetVersion: results.find((item) => item.site === "deployed master reference")?.assetVersion || null,
      routes,
      budgets,
      artifactSizes: { homepageHtmlBytes: rootPage.length, mainJsBytes, mainCssBytes },
      repeatedRunSummary: grouped,
      baselineCandidateComparisons: comparisons,
      interactions: interactionSummary,
      rawResults: results,
      timingGuidance: "LCP and CLS are short-run lab observations; interaction durations are synthetic local proxies, not real-user INP. Min/median/max ranges show repeat variation, not population confidence intervals.",
      violations
    };
    fs.writeFileSync(path.join(outDir, "performance.json"), `${JSON.stringify(report, null, 2)}\n`);

    const lines = ["# Local Performance Lab", "", `- Status: ${report.status}`, `- Commit: ${report.commit}`, `- Reference: deployed master at ${referenceURL}`, `- Reference CSS asset version: ${report.referenceAssetVersion || "not encoded"}`, `- Browser: ${report.browser}`, `- Conditions: 1440×900 CSS px, DPR 1, three fresh-context repetitions per route, no network throttling; third-party resources observed, not blocked. Warm reloads reuse the same context with browser caching enabled.`, `- Budgets for current candidate: HTML ≤ ${budgets.htmlBytes} B; same-origin resource count ≤ ${budgets.firstPartyRequests}; per-route first-party transfer ≤ ${budgets.firstPartyTransferBytes} B; main JS ≤ ${budgets.mainJsBytes} B; main CSS ≤ ${budgets.mainCssBytes} B.`, `- Candidate artifact sizes: homepage HTML ${rootPage.length} B; main JS ${mainJsBytes} B; main CSS ${mainCssBytes} B.`, `- Third-party requests observed by site: ${JSON.stringify(externalRequestsBlocked)}.`, "", "## Cold/warm route measurements", "", "| Site | Route | Cache | Runs | Requests median [min–max] | Transfer B median [min–max] | LCP ms median [min–max] | CLS median [min–max] |", "|---|---|---|---:|---:|---:|---:|---:|"];
    for (const row of grouped) lines.push(`| ${row.site} | ${row.route} | ${row.cache} | ${row.runs} | ${formatRange(row.firstPartyRequests)} | ${formatRange(row.firstPartyTransferBytes)} | ${formatRange(row.lcpMs)} | ${formatRange(row.cls)} |`);
    lines.push("", "## Candidate change from deployed master median", "", "| Route | Cache | Requests Δ% | Transfer bytes Δ% | LCP Δ% | CLS Δ% |", "|---|---|---:|---:|---:|---:|");
    for (const row of comparisons) {
      const percent = (metric) => row[metric].changePercent === null ? "n/a" : `${row[metric].changePercent}%`;
      lines.push(`| ${row.route} | ${row.cache} | ${percent("firstPartyRequests")} | ${percent("firstPartyTransferBytes")} | ${percent("lcpMs")} | ${percent("cls")} |`);
    }
    lines.push("", "## Synthetic interaction proxies", "", "| Site | Interaction | Runs | Median [min–max] ms |", "|---|---|---:|---:|");
    for (const row of interactionSummary) lines.push(`| ${row.site} | ${row.name} | ${row.runs} | ${formatRange(row.durationMs)} |`);
    lines.push("", "Lab values are not real-user INP or guarantees. Timing thresholds remain advisory; stable size/request budgets are enforced. See performance.json for raw repetitions and limitations.", "");
    fs.writeFileSync(path.join(outDir, "performance.md"), lines.join("\n"));
    console.log(`Performance report saved to ${outDir}; ${violations.length} stable budget violations; repeated baseline/current results recorded, timings advisory.`);
    await browser.close();
    if (violations.length) process.exitCode = 1;
  } finally {
    if (browser) await browser.close();
    await stopServer(server);
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
