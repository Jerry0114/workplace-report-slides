import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";

export async function openBrowser() {
  const roots = [
    process.env.REPORT_NODE_MODULES,
    path.resolve(path.dirname(process.execPath), "../node_modules"),
    path.join(os.homedir(), ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules")
  ].filter(Boolean);
  let playwright;
  for (const root of roots) {
    const entry = path.join(root, "playwright/index.mjs");
    if (!fs.existsSync(entry)) continue;
    playwright = await import(pathToFileURL(entry).href);
    break;
  }
  if (!playwright) {
    const require = createRequire(import.meta.url);
    try {
      playwright = require("playwright");
    } catch {
      try {
        playwright = createRequire(path.join(process.cwd(), "package.json"))("playwright");
      } catch {
        throw new Error("找不到 Playwright。请安装依赖，或通过 REPORT_NODE_MODULES 指定位置。");
      }
    }
  }
  const candidates = [
    process.env.REPORT_CHROME,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    process.env.ProgramFiles && path.join(process.env.ProgramFiles, "Google/Chrome/Application/chrome.exe"),
    playwright.chromium.executablePath()
  ];
  const executablePath = candidates.find((file) => file && fs.existsSync(file));
  if (!executablePath) throw new Error("找不到 Chromium 或 Chrome。可通过 REPORT_CHROME 指定路径。");
  return playwright.chromium.launch({ headless: true, executablePath });
}
