#!/usr/bin/env node
/**
 * Build the physical print-book PDF for 《赛博朋克2077编年史》 (185×260mm):
 *   1) Render all 18 Mermaid diagrams into 3x print-ink PNGs via local Chrome CDP
 *   2) Compile semantic Markdown -> Typst 0.15 source & export Cyberpunk-2077-Chronicles.pdf
 *
 * Usage:
 *   node scripts/export_pdf.mjs
 *
 * Requirements:
 *   - Typst 0.15+ (`brew install typst`)
 *   - Node.js 20+ & Python 3 + Pillow
 *   - Local Chrome/Chromium (override via CHROME_BIN=/path/to/chrome)
 *   - `mermaid` installed in ./node_modules, ./scripts/node_modules,
 *     or ../shared/deps/md-pdf-toolchain/node_modules
 */

import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

function runStep(label, cmd, args) {
  console.log(`\n=== ${label} ===`);
  const res = spawnSync(cmd, args, { stdio: "inherit" });
  if (res.error) {
    throw res.error;
  }
  if (res.status !== 0) {
    process.exit(res.status ?? 1);
  }
}

runStep(
  "Step 1/2: Render print-ink Mermaid diagrams (3x PNG)",
  process.execPath,
  [path.join(__dirname, "render_mermaid_diagrams.mjs"), "--png"]
);

runStep(
  "Step 2/2: Compile semantic Typst print book -> Cyberpunk-2077-Chronicles.pdf",
  "python3",
  [path.join(__dirname, "build_print_book.py")]
);
