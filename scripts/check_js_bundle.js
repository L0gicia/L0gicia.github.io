#!/usr/bin/env node
"use strict";

const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), "site-js-check-"));
const generated = path.join(tempDir, "main.min.js");
const inputs = [
  "node_modules/jquery/dist/jquery.min.js",
  "assets/js/plugins/jquery.greedy-navigation.js",
  "assets/js/_main.js",
  "assets/js/theme.js"
].map((file) => path.join(root, file));

try {
  execFileSync(path.join(root, "node_modules/.bin/uglifyjs"), [...inputs, "-c", "-m", "-o", generated], { stdio: "inherit" });
  const current = fs.readFileSync(path.join(root, "assets/js/main.min.js"));
  const rebuilt = fs.readFileSync(generated);
  if (!current.equals(rebuilt)) {
    console.error("assets/js/main.min.js is out of date; run npm run build:js and commit the generated bundle.");
    process.exitCode = 1;
  } else {
    console.log("Compiled JavaScript matches its sources.");
  }
} finally {
  fs.rmSync(tempDir, { recursive: true, force: true });
}
