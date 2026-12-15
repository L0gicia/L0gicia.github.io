"use strict";

const { defineConfig } = require("@playwright/test");
const path = require("node:path");

const baseURL = process.env.VISUAL_BASE_URL || "http://127.0.0.1:4174";

module.exports = defineConfig({
  testDir: "./tests/visual",
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: "list",
  timeout: 90000,
  expect: { timeout: 3000 },
  snapshotPathTemplate: process.env.VISUAL_SNAPSHOT_DIR
    ? path.join(path.resolve(process.env.VISUAL_SNAPSHOT_DIR), "{arg}--{platform}{ext}")
    : "{testDir}/{testFilePath}-snapshots/{arg}-{projectName}-{platform}{ext}",
  use: {
    browserName: "chromium",
    baseURL,
    ignoreHTTPSErrors: true,
    viewport: { width: 96, height: 80 },
    deviceScaleFactor: 1,
    trace: "retain-on-failure"
  },
  webServer: process.env.VISUAL_BASE_URL ? undefined : {
    command: "python3 -m http.server 4174 --bind 127.0.0.1 --directory _site",
    url: "http://127.0.0.1:4174/",
    reuseExistingServer: !process.env.CI,
    timeout: 15000
  }
});
