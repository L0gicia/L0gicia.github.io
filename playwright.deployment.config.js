"use strict";

const { defineConfig } = require("@playwright/test");

if (!process.env.LIVE_SITE_URL) throw new Error("LIVE_SITE_URL must point to the deployed site root");

module.exports = defineConfig({
  testDir: "./tests/deployment",
  fullyParallel: false,
  forbidOnly: true,
  retries: 0,
  workers: 1,
  reporter: "list",
  timeout: 30000,
  expect: { timeout: 10000 },
  use: {
    baseURL: process.env.LIVE_SITE_URL.endsWith("/") ? process.env.LIVE_SITE_URL : `${process.env.LIVE_SITE_URL}/`,
    trace: "retain-on-failure",
    screenshot: "only-on-failure"
  },
  projects: [{ name: "deployed-chromium", use: { browserName: "chromium" } }]
});
