"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const siteDir = path.resolve(process.env.PLAYWRIGHT_SITE_DIR || path.join(root, "_site-browser"));
const output = path.resolve(process.env.REVIEW_MATRIX_DIR || ".artifacts/review-candidate");
// The test build hard-codes this local origin in _config.browser-tests.yml.
const port = Number(process.env.REVIEW_MATRIX_PORT || 4174);
const routes = [
  ["home", "/"], ["portfolio", "/portfolio/"], ["talks", "/talks/"],
  ["teaching", "/teaching/"], ["coursework", "/coursework/"], ["cv", "/cv/"]
];
const viewports = [{ label: "mobile", width: 390, height: 844 }, { label: "desktop", width: 1440, height: 1000 }];
for (const width of [768, 1024, 1180]) viewports.push({ label: `intermediate-${width}`, width, height: 900, routes: ["coursework"] });

async function waitForServer(url, child) {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    if (child.exitCode !== null) throw new Error(`Local preview server exited (${child.exitCode})`);
    try { const response = await fetch(url); if (response.ok) return; } catch (_) { /* start-up */ }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error("Local preview server did not become ready");
}

async function stopServer(child) {
  if (child.exitCode !== null || child.signalCode !== null) return;
  await new Promise((resolve) => {
    const timeout = setTimeout(() => child.kill("SIGKILL"), 2000);
    child.once("exit", () => { clearTimeout(timeout); resolve(); });
    child.kill("SIGTERM");
  });
}

async function main() {
  if (!fs.existsSync(path.join(siteDir, "index.html"))) throw new Error("Build the browser-test site into _site-browser first");
  fs.rmSync(output, { recursive: true, force: true });
  fs.mkdirSync(output, { recursive: true });
  const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1", "--directory", siteDir], { cwd: root, stdio: "ignore" });
  let browser;
  try {
    const baseURL = `http://127.0.0.1:${port}/`;
    await waitForServer(baseURL, server);
    browser = await chromium.launch();
    const version = browser.version();
    const context = await browser.newContext();
    const mathJaxBundle = require.resolve("mathjax/tex-mml-chtml.js");
    const fontRoot = path.dirname(require.resolve("@mathjax/mathjax-newcm-font/package.json"));
    await context.route("**/*", async (route) => {
      const url = new URL(route.request().url());
      if (url.origin === "https://cdn.jsdelivr.net") {
        if (url.pathname === "/npm/mathjax@4.0.0/tex-mml-chtml.js") return route.fulfill({ path: mathJaxBundle, contentType: "application/javascript" });
        const prefix = "/npm/@mathjax/mathjax-newcm-font/";
        if (url.pathname.startsWith(prefix)) {
          const asset = path.resolve(fontRoot, url.pathname.slice(prefix.length));
          if (asset.startsWith(`${fontRoot}${path.sep}`)) return route.fulfill({ path: asset });
        }
      }
      if (url.origin !== new URL(baseURL).origin) return route.abort();
      return route.continue();
    });
    const page = await context.newPage();
    let total = 0;
    for (const routeInfo of routes) {
      for (const theme of ["light", "dark"]) {
        for (const viewport of viewports.filter((item) => !item.routes || item.routes.includes(routeInfo[0]))) {
          for (const collapsed of [false, true]) {
            await page.setViewportSize({ width: viewport.width, height: viewport.height });
            await page.goto(baseURL);
            await page.evaluate(([selectedTheme, sidebarCollapsed]) => {
              localStorage.setItem("theme", selectedTheme);
              localStorage.setItem("profile-sidebar-collapsed", String(sidebarCollapsed));
            }, [theme, collapsed]);
            await page.goto(new URL(routeInfo[1], baseURL).toString(), { waitUntil: "domcontentloaded" });
            await page.evaluate(() => document.fonts.ready);
            await page.waitForTimeout(100);
            const file = `${routeInfo[0]}-${theme}-${viewport.label}-sidebar-${collapsed ? "collapsed" : "shown"}.png`;
            await page.screenshot({ path: path.join(output, file), fullPage: true, animations: "disabled" });
            total += 1;
          }
        }
      }
    }
    const manifest = {
      status: "candidate; not personally approved",
      commit: process.env.GITHUB_SHA || "local working tree",
      browser: `Playwright Chromium ${version}`,
      generatedAt: new Date().toISOString(),
      screenshotCount: total,
      routes: routes.map(([label, route]) => ({ label, route })),
      themes: ["light", "dark"],
      sidebar: ["shown", "collapsed"],
      viewports: viewports.map(({ label, width, height }) => ({ label, width, height })),
      note: "Full-page captures are for owner visual review. They preserve the historical approved baseline and do not constitute personal visual, physical-device, VoiceOver or other assistive-technology approval."
    };
    fs.writeFileSync(path.join(output, "manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`);
    fs.writeFileSync(path.join(output, "README.md"), `# Candidate Review Capture Matrix\n\n${total} full-page PNG captures: six primary routes, light and dark themes, mobile and desktop widths, and both sidebar states; coursework also includes 768, 1024, and 1180 CSS-pixel intermediate widths. Browser: Playwright Chromium ${version}. Generated at ${manifest.generatedAt}.\n\nThese are technical review candidates only. They do not replace the historical approved visual baseline or establish owner approval, physical iPhone behavior, VoiceOver, or other assistive-technology compatibility. See manifest.json for exact states.\n`);
    console.log(`Captured ${total} candidate screenshots to ${output}`);
    await context.close();
  } finally {
    if (browser) await browser.close();
    await stopServer(server);
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
