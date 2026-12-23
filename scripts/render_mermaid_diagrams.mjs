#!/usr/bin/env node
/**
 * Render all Mermaid diagrams across chapters/01-*.md .. chapters/10-*.md
 * into print-book monochrome + archival crimson assets in os.tmpdir()/cp2077-typst-build/diagrams/.
 *
 * Outputs:
 *   - diag-01.svg .. diag-18.svg (with htmlLabels: false, for SVG check)
 *   - diag-01.png .. diag-18.png (3x high-DPI cropped print PNGs with htmlLabels: true fallback)
 *   - manifest.json mapping diagram index -> { chapterFile, blockIndex, svg, png, width, height }
 */

import fs from "node:fs";
import fsp from "node:fs/promises";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PROJECT_DIR = path.resolve(__dirname, "..");
const WORKSPACE_ROOT = path.resolve(PROJECT_DIR, "..");
const CHAPTERS_DIR = path.join(PROJECT_DIR, "chapters");

const BUILD_DIR = path.join(os.tmpdir(), "cp2077-typst-build");
const DIAG_DIR = path.join(BUILD_DIR, "diagrams");
const CHROME_PROFILE = path.join(BUILD_DIR, "chrome-mermaid-profile");
const FORMAT_MODE = process.argv.includes("--svg") ? "svg" : process.argv.includes("--both") ? "both" : "png";

function resolveDepFile(relPath) {
  const candidates = [
    path.join(PROJECT_DIR, "node_modules", relPath),
    path.join(PROJECT_DIR, "scripts", "node_modules", relPath),
    path.join(WORKSPACE_ROOT, "shared", "deps", "md-pdf-toolchain", "node_modules", relPath),
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  throw new Error(`Missing dependency file: ${relPath}`);
}

function resolveChromeBin() {
  if (process.env.CHROME_BIN && fs.existsSync(process.env.CHROME_BIN)) return process.env.CHROME_BIN;
  const candidates = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  throw new Error("Could not locate Chrome/Chromium executable.");
}

const MERMAID_BUNDLE = resolveDepFile(path.join("mermaid", "dist", "mermaid.min.js"));
const CHROME_BIN = resolveChromeBin();

function extractAllDiagrams() {
  const files = fs
    .readdirSync(CHAPTERS_DIR)
    .filter((f) => /^\d{2}-.*\.md$/.test(f))
    .sort();
  const diagrams = [];
  for (const fn of files) {
    const text = fs.readFileSync(path.join(CHAPTERS_DIR, fn), "utf-8");
    const regex = /```mermaid\s*\r?\n([\s\S]*?)```/g;
    let m;
    let blockIndex = 0;
    while ((m = regex.exec(text)) !== null) {
      blockIndex += 1;
      const globalIdx = diagrams.length + 1;
      diagrams.push({
        id: `diag-${String(globalIdx).padStart(2, "0")}`,
        index: globalIdx,
        chapterFile: fn,
        blockIndex,
        code: m[1].trim(),
      });
    }
  }
  return diagrams;
}

function escapeHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function buildRenderHtml(diagrams, htmlLabels) {
  const divs = diagrams
    .map(
      (d) =>
        `<div class="diag-slot" id="${d.id}" data-id="${d.id}"><div class="mermaid">${escapeHtml(d.code)}</div></div>`
    )
    .join("\n");
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
  html, body {
    margin: 0;
    padding: 0;
    background: #F4F1EA;
    font-family: "Lantinghei SC", "PingFang SC", "Hiragino Sans GB", sans-serif;
  }
  .diag-slot {
    display: inline-block;
    padding: 12px 14px;
    background: #F4F1EA;
    margin: 16px;
  }
  .diag-slot svg {
    display: block;
    background: #F4F1EA;
  }
  /* Elevate node contrast for crisp book-print ink aesthetic */
  .diag-slot .node rect,
  .diag-slot .node polygon,
  .diag-slot .node circle,
  .diag-slot .node ellipse {
    fill: #FFFFFF !important;
    stroke: #1C1917 !important;
    stroke-width: 1.2px !important;
  }
  .diag-slot .cluster rect {
    fill: #EFEBE1 !important;
    stroke: #726B63 !important;
    stroke-width: 0.9px !important;
    stroke-dasharray: 4 2 !important;
  }
  .diag-slot .edgePath path {
    stroke: #3F3B37 !important;
    stroke-width: 1.15px !important;
  }
  .diag-slot .arrowheadPath {
    fill: #3F3B37 !important;
    stroke: #3F3B37 !important;
  }
  .diag-slot .edgeLabel,
  .diag-slot .edgeLabel span,
  .diag-slot .edgeLabel p {
    background-color: #F4F1EA !important;
    color: #A61C3C !important;
    font-size: 11px !important;
  }
  .diag-slot .nodeLabel,
  .diag-slot .label,
  .diag-slot text {
    color: #1C1917 !important;
    fill: #1C1917 !important;
  }
  .diag-slot .nodeLabel {
    padding: 2px 7px !important;
    line-height: 1.42 !important;
    display: inline-block !important;
  }
  .diag-slot foreignObject {
    overflow: visible !important;
  }
  .diag-slot .cluster-label span,
  .diag-slot .cluster-label text {
    color: #57534E !important;
    fill: #57534E !important;
    font-weight: 700 !important;
  }
</style>
</head>
<body>
${divs}
<script src="/mermaid.min.js"></script>
<script>
(async function () {
  window.__ERRORS__ = [];
  window.__SVGS__ = {};
  try {
    mermaid.initialize({
      startOnLoad: false,
      securityLevel: "loose",
      theme: "base",
      themeVariables: {
        background: "#F4F1EA",
        fontFamily: '"Lantinghei SC", "PingFang SC", sans-serif',
        fontSize: "12px",
        primaryColor: "#FFFFFF",
        primaryTextColor: "#1C1917",
        primaryBorderColor: "#1C1917",
        secondaryColor: "#EFEBE1",
        secondaryTextColor: "#1C1917",
        secondaryBorderColor: "#57534E",
        tertiaryColor: "#F4F1EA",
        tertiaryTextColor: "#1C1917",
        tertiaryBorderColor: "#726B63",
        lineColor: "#3F3B37",
        textColor: "#1C1917",
        clusterBkg: "#EFEBE1",
        clusterBorder: "#726B63",
        edgeLabelBackground: "#F4F1EA"
      },
      flowchart: {
        useMaxWidth: false,
        htmlLabels: ${htmlLabels ? "true" : "false"},
        curve: "linear",
        padding: 15,
        nodeSpacing: 22,
        rankSpacing: 28
      }
    });
    const slots = Array.from(document.querySelectorAll(".diag-slot"));
    for (const slot of slots) {
      const id = slot.getAttribute("data-id");
      const mDiv = slot.querySelector(".mermaid");
      try {
        await mermaid.run({ nodes: [mDiv] });
        const svg = slot.querySelector("svg");
        if (svg) {
          svg.setAttribute("xmlns", "http://www.w3.org/2000/svg");
          window.__SVGS__[id] = svg.outerHTML;
        }
      } catch (err) {
        window.__ERRORS__.push({ id, msg: String(err && err.message ? err.message : err) });
      }
    }
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
  } catch (e) {
    window.__ERRORS__.push({ id: "global", msg: String(e) });
  }
  window.__READY__ = true;
})();
</script>
</body>
</html>`;
}

function startServer(htmlContent) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const p = (req.url || "/").split("?")[0];
      if (p === "/render.html") {
        res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
        res.end(htmlContent);
      } else if (p === "/mermaid.min.js") {
        res.writeHead(200, { "Content-Type": "application/javascript; charset=utf-8" });
        fs.createReadStream(MERMAID_BUNDLE).pipe(res);
      } else {
        res.writeHead(404);
        res.end("Not found");
      }
    });
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => resolve({ server, port: server.address().port }));
  });
}

function launchChrome() {
  fs.mkdirSync(CHROME_PROFILE, { recursive: true });
  return new Promise((resolve, reject) => {
    const child = spawn(
      CHROME_BIN,
      [
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-background-networking",
        "--remote-debugging-port=0",
        `--user-data-dir=${CHROME_PROFILE}`,
        "about:blank",
      ],
      { stdio: ["ignore", "ignore", "pipe"] }
    );
    let stderrBuf = "", resolved = false;
    const timer = setTimeout(() => {
      if (!resolved) { child.kill("SIGKILL"); reject(new Error("Chrome launch timeout")); }
    }, 20000);
    child.stderr.on("data", (c) => {
      stderrBuf += c.toString("utf-8");
      const m = stderrBuf.match(/DevTools listening on (ws:\/\/127\.0\.0\.1:\d+\/\S+)/);
      if (m && !resolved) { resolved = true; clearTimeout(timer); resolve({ child, wsUrl: m[1] }); }
    });
  });
}

class CdpClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.ready = new Promise((res, rej) => {
      this.ws.addEventListener("open", res, { once: true });
      this.ws.addEventListener("error", (ev) => rej(ev.error || new Error("WS error")), { once: true });
    });
    this.ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(String(ev.data));
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
      }
    });
  }
  send(method, params = {}, sessionId = undefined) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify(sessionId ? { id, method, params, sessionId } : { id, method, params }));
    });
  }
  close() { try { this.ws.close(); } catch {} }
}

async function renderPass(diagrams, htmlLabels, capturePng) {
  const html = buildRenderHtml(diagrams, htmlLabels);
  const { server, port } = await startServer(html);
  const { child, wsUrl } = await launchChrome();
  const cdp = new CdpClient(wsUrl);
  const results = {};
  try {
    await cdp.ready;
    const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
    await cdp.send("Page.enable", {}, sessionId);
    await cdp.send("Runtime.enable", {}, sessionId);
    await cdp.send(
      "Emulation.setDeviceMetricsOverride",
      { width: 2200, height: 1400, deviceScaleFactor: 3, mobile: false },
      sessionId
    );
    await cdp.send("Page.navigate", { url: `http://127.0.0.1:${port}/render.html` }, sessionId);

    for (let i = 0; i < 200; i++) {
      const r = await cdp.send(
        "Runtime.evaluate",
        { expression: "window.__READY__ === true", returnByValue: true },
        sessionId
      );
      if (r?.result?.value === true) break;
      await new Promise((res) => setTimeout(res, 200));
    }

    const errsEval = await cdp.send(
      "Runtime.evaluate",
      { expression: "JSON.stringify(window.__ERRORS__)", returnByValue: true },
      sessionId
    );
    const errs = JSON.parse(errsEval.result.value || "[]");
    if (errs.length > 0) {
      throw new Error(`Mermaid render errors: ${JSON.stringify(errs)}`);
    }

    for (const d of diagrams) {
      if (!capturePng) {
        const svgEval = await cdp.send(
          "Runtime.evaluate",
          { expression: `window.__SVGS__[${JSON.stringify(d.id)}] || ""`, returnByValue: true },
          sessionId
        );
        const svgStr = svgEval.result.value;
        if (!svgStr) throw new Error(`Empty SVG for ${d.id}`);
        const svgPath = path.join(DIAG_DIR, `${d.id}.svg`);
        await fsp.writeFile(svgPath, svgStr, "utf-8");
        results[d.id] = { svg: svgPath };
      } else {
        // Scroll slot into view and measure rect in viewport coordinates
        const rectEval = await cdp.send(
          "Runtime.evaluate",
          {
            expression: `(function() {
              const el = document.getElementById(${JSON.stringify(d.id)});
              el.scrollIntoView({ behavior: "instant", block: "start", inline: "start" });
              const r = el.getBoundingClientRect();
              return JSON.stringify({
                x: Math.max(0, Math.floor(r.left + window.scrollX)),
                y: Math.max(0, Math.floor(r.top + window.scrollY)),
                width: Math.ceil(r.width),
                height: Math.ceil(r.height)
              });
            })()`,
            returnByValue: true,
          },
          sessionId
        );
        const rect = JSON.parse(rectEval.result.value);
        const shot = await cdp.send(
          "Page.captureScreenshot",
          {
            format: "png",
            captureBeyondViewport: true,
            clip: { x: rect.x, y: rect.y, width: rect.width, height: rect.height, scale: 1 },
          },
          sessionId
        );
        const pngPath = path.join(DIAG_DIR, `${d.id}.png`);
        await fsp.writeFile(pngPath, Buffer.from(shot.data, "base64"));
        results[d.id] = { png: pngPath, width: rect.width, height: rect.height };
      }
    }
  } finally {
    await cdp.send("Browser.close").catch(() => {});
    cdp.close();
    child.kill("SIGTERM");
    server.close();
  }
  return results;
}

async function main() {
  await fsp.mkdir(DIAG_DIR, { recursive: true });
  const diagrams = extractAllDiagrams();
  console.log(`Found ${diagrams.length} Mermaid diagrams across chapters/. Mode=${FORMAT_MODE}`);

  let svgRes = {};
  let pngRes = {};
  if (FORMAT_MODE === "svg" || FORMAT_MODE === "both") {
    console.log("Rendering clean vector SVGs (htmlLabels: false)...");
    svgRes = await renderPass(diagrams, false, false);
  }
  if (FORMAT_MODE === "png" || FORMAT_MODE === "both") {
    console.log("Rendering 3x high-DPI print PNGs (htmlLabels: true)...");
    pngRes = await renderPass(diagrams, true, true);
  }

  const manifest = diagrams.map((d) => ({
    id: d.id,
    index: d.index,
    chapterFile: d.chapterFile,
    blockIndex: d.blockIndex,
    svg: svgRes[d.id]?.svg || null,
    png: pngRes[d.id]?.png || null,
    width: pngRes[d.id]?.width || null,
    height: pngRes[d.id]?.height || null,
  }));

  await fsp.writeFile(path.join(DIAG_DIR, "manifest.json"), JSON.stringify(manifest, null, 2), "utf-8");
  console.log(`SUCCESS: Rendered ${manifest.length} diagrams -> ${DIAG_DIR}`);
}

main().catch((e) => {
  console.error("MERMAID RENDER FAILED:", e);
  process.exit(1);
});
