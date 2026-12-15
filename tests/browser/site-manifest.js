"use strict";

const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const script = path.resolve(__dirname, "../../scripts/site_manifest.py");
const manifestPath = process.env.SITE_MANIFEST_PATH || path.resolve(process.env.PLAYWRIGHT_SITE_DIR || "_site", "site-manifest.json");
const manifest = fs.existsSync(manifestPath)
  ? JSON.parse(fs.readFileSync(manifestPath, "utf8"))
  : JSON.parse(execFileSync("python3", [script, "--root", process.cwd()], { encoding: "utf8" }));

module.exports = manifest;
