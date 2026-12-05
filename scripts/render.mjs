import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { parseArgs } from "node:util";
import { pathToFileURL } from "node:url";
import { openBrowser } from "./runtime.mjs";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    "4k": { type: "boolean" },
    check: { type: "boolean" },
    out: { type: "string" }
  }
});
if (positionals.length !== 1 || (values.check && values.out)) {
  throw new Error("用法：node scripts/render.mjs DECK [--check | --out DIR] [--4k]");
}
const deckRoot = await fs.realpath(positionals[0]);
const entry = pathToFileURL(path.join(deckRoot, "index.html"));
const output = path.resolve(values.out || path.join(deckRoot, "exports", "png"));
const browser = await openBrowser();
let staging;
try {
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 },
    deviceScaleFactor: values["4k"] ? 2 : 1, offline: true });
  const page = await context.newPage();
  const errors = new Set();
  page.on("pageerror", (error) => errors.add(error.message));
  page.on("request", (request) => {
    const url = request.url();
    if (/^https?:/.test(url) || (url.startsWith("file:") &&
        !url.startsWith(pathToFileURL(deckRoot + path.sep).href))) errors.add("目录外资源 " + url);
  });
  page.on("requestfailed", (request) => {
    if (!request.failure()?.errorText.includes("ERR_ABORTED")) errors.add("资源加载失败 " + request.url());
  });

  function checkBrowser() {
    assert.equal(errors.size, 0, [...errors].join("\n"));
  }

  await page.goto(entry.href, { waitUntil: "load" });
  checkBrowser();
  const records = await page.evaluate(() => window.REPORT_DECK?.slides);
  assert(Array.isArray(records) && records.length > 0, "请输入至少一页的汇报");
  assert(records.every((r) => typeof r.id === "string" && /^[a-z0-9-]+$/i.test(r.id) &&
    typeof r.kind === "string" && /^[a-z0-9-]+$/i.test(r.kind) &&
    typeof r.title === "string" && r.title.trim()), "请检查每页 id、kind 和 title");
  assert.equal(new Set(records.map((r) => r.id)).size, records.length, "页面 id 必须唯一");

  const position = page.locator("#position");
  await page.keyboard.press("End");
  assert.equal(await position.textContent(), records.length + " / " + records.length);
  await page.keyboard.press("Home");
  if (records.length > 1) {
    await page.keyboard.press("ArrowRight");
    assert.equal(await position.textContent(), "2 / " + records.length);
  }
  await page.locator("#overview-toggle").click();
  await page.locator("#slide-list button").first().click();
  assert.equal(await position.textContent(), "1 / " + records.length);
  await page.locator("#fullscreen").click();
  await page.waitForFunction(() => Boolean(document.fullscreenElement));
  assert.deepEqual(await page.evaluate(() => {
    const stage = document.getElementById("stage");
    return [stage.clientWidth, stage.clientHeight];
  }), [1920, 1080], "全屏画布需占满视口");
  await page.evaluate(() => document.exitFullscreen());
  await page.setViewportSize({ width: 860, height: 640 });
  await page.waitForFunction(() => {
    const stage = document.getElementById("stage").getBoundingClientRect();
    const slide = document.getElementById("slide").getBoundingClientRect();
    return slide.width > 1 && slide.left >= stage.left - 1 && slide.right <= stage.right + 1 &&
      slide.top >= stage.top - 1 && slide.bottom <= stage.bottom + 1;
  });
  await page.setViewportSize({ width: 1920, height: 1080 });

  if (!values.check) {
    await fs.mkdir(path.dirname(output), { recursive: true });
    try {
      await fs.lstat(output);
      throw new Error("导出目录已存在，请选择一个新目录：" + output);
    } catch (error) {
      if (error.code !== "ENOENT") throw error;
    }
    staging = await fs.mkdtemp(path.join(path.dirname(output), ".report-png-"));
  }
  const manifest = [];
  for (const [index, record] of records.entries()) {
    const url = new URL(entry);
    url.search = "?capture=1&page=" + (index + 1);
    await page.goto(url.href, { waitUntil: "load" });
    checkBrowser();
    const slide = page.locator("#slide[data-ready=true]");
    await slide.waitFor({ timeout: 5000 });
    const problems = await page.evaluate(async () => {
      await document.fonts.ready;
      const frame = document.getElementById("slide");
      const bounds = frame.getBoundingClientRect();
      const problems = [];
      if (bounds.width !== 1920 || bounds.height !== 1080) problems.push("画布尺寸有误");
      for (const node of frame.querySelectorAll("*")) {
        if (!node.getClientRects().length) continue;
        if (node instanceof HTMLImageElement && !node.naturalWidth) problems.push("缺图 " + node.alt);
        const rect = node.getBoundingClientRect();
        if (rect.left < bounds.left - 1 || rect.top < bounds.top - 1 ||
            rect.right > bounds.right + 1 || rect.bottom > bounds.bottom + 1) {
          problems.push("超出画布 " + node.tagName + " " + node.className);
        }
        if (node instanceof HTMLElement && node.clientWidth && node.clientHeight &&
          (node.scrollWidth > node.clientWidth + 2 || node.scrollHeight > node.clientHeight + 2)) {
          problems.push("内容溢出 " + node.tagName + " " + node.className);
        }
      }
      return [...new Set(problems)];
    });
    checkBrowser();
    assert.deepEqual(problems, [], "第 " + (index + 1) + " 页：" + problems.join("，"));
    if (staging) {
      const name = String(index + 1).padStart(2, "0") + "-" + record.id + ".png";
      await slide.screenshot({ path: path.join(staging, name), animations: "disabled" });
      manifest.push({ page: index + 1, image: name, title: record.title });
    }
  }
  if (staging) {
    await fs.writeFile(path.join(staging, "index.json"), JSON.stringify(manifest, null, 2) + "\n");
    await fs.rename(staging, output);
    staging = undefined;
  }
  console.log(records.length + " 页检查通过。");
  if (!values.check) console.log((values["4k"] ? "3840×2160" : "1920×1080") + " PNG：" + output);
} finally {
  await browser.close();
  if (staging) await fs.rm(staging, { recursive: true, force: true });
}
