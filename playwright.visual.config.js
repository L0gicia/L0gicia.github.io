"use strict";

const { defineConfig } = require("@playwright/test");

module.exports = defineConfig({
  testDir: "./tests/visual",
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: "list",
  timeout: 15000,
  expect: { timeout: 3000 },
  snapshotPathTemplate: "{testDir}/{testFilePath}-snapshots/{arg}-{projectName}-{platform}{ext}",
  use: {
    browserName: "chromium",
    viewport: { width: 96, height: 80 },
    deviceScaleFactor: 1,
    trace: "retain-on-failure"
  }
});
