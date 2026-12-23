#!/usr/bin/env node
/*
 * sync_fallback.mjs - refresh the inline fallback blocks in docs/index.html
 * from docs/data/tracker.json using the exact renderers in docs/app.js.
 *
 * This is optional: over HTTP (GitHub Pages, python -m http.server) the page
 * fetches docs/data/tracker.json at load time. The inline fallback is only
 * what file:// previews and no-JS visitors see, so run this after editing
 * tracker.json if you want those to match too.
 *
 *   node docs/tools/sync_fallback.mjs
 */
import { createRequire } from "node:module";
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const docsDir = resolve(here, "..");
const indexPath = resolve(docsDir, "index.html");
const dataPath = resolve(docsDir, "data", "tracker.json");

if (!existsSync(indexPath)) {
  console.error("sync_fallback: docs/index.html not found at " + indexPath);
  process.exit(1);
}

const require = createRequire(import.meta.url);
const tracker = require(resolve(docsDir, "app.js"));
const data = JSON.parse(readFileSync(dataPath, "utf8"));

// Work in LF, but remember the checkout's line endings (core.autocrlf=true on
// Windows produces CRLF) so a no-op run leaves the file byte-identical and a
// real refresh keeps the file's existing line-ending style.
const raw = readFileSync(indexPath, "utf8");
const eol = raw.includes("\r\n") ? "\r\n" : "\n";
let html = raw.replace(/\r\n/g, "\n");
let updated = 0;
let missing = 0;

for (const [name, render] of Object.entries(tracker.BLOCKS)) {
  const start = `<!-- fallback:${name}:start -->`;
  const end = `<!-- fallback:${name}:end -->`;
  const a = html.indexOf(start);
  const b = html.indexOf(end);
  if (a === -1 || b === -1 || b < a) {
    console.error(`sync_fallback: missing fallback markers for "${name}"`);
    missing += 1;
    continue;
  }
  const rendered = render(data, false);
  const next = html.slice(0, a + start.length) + "\n" + rendered + "\n" + html.slice(b);
  if (next !== html) {
    updated += 1;
    html = next;
  }
}

if (updated > 0) {
  writeFileSync(indexPath, eol === "\r\n" ? html.replace(/\n/g, "\r\n") : html, "utf8");
}
console.log(`sync_fallback: ${updated} block(s) refreshed, ${missing} missing marker(s). Source: docs/data/tracker.json`);
if (missing > 0) {
  process.exit(1);
}
