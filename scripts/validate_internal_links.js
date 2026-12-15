#!/usr/bin/env node
"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
const root = path.resolve(process.env.SITE_DIR || path.join(__dirname, "..", "_site"));
const siteConfig = JSON.parse(execFileSync("python3", ["-c", "import json,sys,yaml; c=yaml.safe_load(open(sys.argv[1])); print(json.dumps({'url': c['url'], 'baseurl': c.get('baseurl', '')}))", process.env.SITE_CONFIG || path.resolve(__dirname, "..", "_config.yml")], { encoding: "utf8" }));
const origin = new URL(siteConfig.url).origin;
const basePath = (siteConfig.baseurl || "").replace(/\/$/, "");
const htmlFiles = [];
const errors = [];

function collect(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const absolute = path.join(dir, entry.name);
    if (entry.isDirectory()) collect(absolute);
    else if (entry.isFile() && entry.name.endsWith(".html")) htmlFiles.push(absolute);
  }
}

function attrs(tag) {
  const result = {};
  for (const match of tag.matchAll(/([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/g)) {
    result[match[1].toLowerCase()] = match[2] ?? match[3] ?? match[4] ?? "";
  }
  return result;
}

function targetFile(urlPath) {
  let decoded;
  try { decoded = decodeURIComponent(urlPath); }
  catch { return null; }
  const relative = decoded.replace(/^\/+/, "");
  const candidates = decoded.endsWith("/")
    ? [path.join(root, relative, "index.html")]
    : [path.join(root, relative), path.join(root, `${relative}.html`), path.join(root, relative, "index.html")];
  return candidates.find((candidate) => candidate.startsWith(root + path.sep) && fs.existsSync(candidate) && fs.statSync(candidate).isFile()) || (decoded === "/" ? path.join(root, "index.html") : null);
}

function validateReference(reference, sourceName) {
  if (!reference || /^(?:mailto:|tel:|javascript:|data:|blob:)/i.test(reference)) return;
  const resolved = new URL(reference, `${origin}${basePath}/${sourceName}`);
  if (resolved.origin !== origin) return;
  linkCount += 1;
  if (basePath && resolved.pathname !== basePath && !resolved.pathname.startsWith(`${basePath}/`)) {
    errors.push(`${sourceName}: local target outside baseurl ${reference}`);
    return;
  }
  const target = targetFile(resolved.pathname.slice(basePath.length) || "/");
  if (!target) {
    errors.push(`${sourceName}: missing local target ${reference}`);
    return;
  }
  if (resolved.hash) {
    if (!idCache.has(target)) idCache.set(target, collectIds(target));
    const fragment = decodeURIComponent(resolved.hash.slice(1));
    if (!idCache.get(target).has(fragment)) errors.push(`${sourceName}: missing fragment ${reference}`);
  }
}

function collectIds(file) {
  const html = fs.readFileSync(file, "utf8");
  return new Set([...html.matchAll(/\bid\s*=\s*(?:"([^"]*)"|'([^']*)')/g)].map((match) => match[1] ?? match[2]));
}

if (!fs.existsSync(root)) {
  console.error("Missing _site output. Build the site before validating links.");
  process.exit(1);
}

collect(root);
const idCache = new Map();
let linkCount = 0;
for (const sourceFile of htmlFiles) {
  const html = fs.readFileSync(sourceFile, "utf8");
  const sourceName = path.relative(root, sourceFile);
  for (const tagMatch of html.matchAll(/<(a|area|link|script|img|source|iframe|video|audio)\b[^>]*>/gi)) {
    const tag = tagMatch[0];
    const values = attrs(tag);
    for (const reference of [values.href, values.src, values.poster]) validateReference(reference, sourceName);
    if (values.srcset) {
      for (const candidate of values.srcset.split(",")) validateReference(candidate.trim().split(/\s+/)[0], sourceName);
    }
  }
}

function collectCss(dir, cssFiles = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const absolute = path.join(dir, entry.name);
    if (entry.isDirectory()) collectCss(absolute, cssFiles);
    else if (entry.isFile() && entry.name.endsWith(".css")) cssFiles.push(absolute);
  }
  return cssFiles;
}

for (const cssFile of collectCss(root)) {
  const css = fs.readFileSync(cssFile, "utf8");
  const sourceName = path.relative(root, cssFile);
  for (const match of css.matchAll(/url\(\s*(['"]?)(.*?)\1\s*\)/gi)) {
    validateReference(match[2].trim(), sourceName);
  }
}

if (errors.length) {
  console.error(errors.join("\n"));
  console.error(`Found ${errors.length} broken local references across ${htmlFiles.length} HTML pages.`);
  process.exit(1);
}
console.log(`Validated ${linkCount} local references across ${htmlFiles.length} HTML pages.`);
