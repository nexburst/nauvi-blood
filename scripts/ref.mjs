// Pictures and measures of the original UI, to compare with ours. It is the Svelte app of v0.5.0 on its fake backend (built once with
// `vite build` from test.html, see REF_UI), in a headless Chrome at 1280x800.
//
//   node scripts/ref.mjs OUT.png [--light] [--size 1280x800] [--view v1/pods] [--steps FILE.mjs] [--boxes 'css selector']...
//
// FILE.mjs: `export const init = (cluster, fake) => {..}` runs in the page before the app starts (both optional: it may change
// the fake cluster), `export default async (page) => {..}` drives it (Playwright's page). --boxes prints, for everything that matches,
// its rectangle, text and the styles that matter.
import { createRequire } from "node:module";
import { readFileSync, existsSync } from "node:fs";
import { extname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
const UI = process.env.REF_UI;
if (!UI) throw new Error("set REF_UI to the folder of the original's ui-src with node_modules and dist-ref");
const { chromium } = createRequire(join(UI, "package.json"))("@playwright/test");
const args = process.argv.slice(2), out = args.shift(), opt = { boxes: [] };
for (let i = 0; i < args.length; i++) {
  const k = args[i].slice(2);
  if (k === "light") opt.light = true; else if (k === "boxes") opt.boxes.push(args[++i]); else opt[k] = args[++i];
}
const [width, height] = (opt.size ?? "1280x800").split("x").map(Number);
const type = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".woff": "font/woff", ".svg": "image/svg+xml" };
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await (await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, colorScheme: opt.light ? "light" : "dark", reducedMotion: "reduce" })).newPage();
await page.route("**/*", (r) => {
  const u = new URL(r.request().url()), f = join(UI, "dist-ref", u.pathname);
  if (u.hostname !== "ref.test" || !existsSync(f)) return r.fulfill({ status: 404, body: "" });
  return r.fulfill({ body: readFileSync(f), contentType: type[extname(f)] ?? "application/octet-stream" });
});
page.on("pageerror", (e) => console.error("page error:", e.message));
const steps = opt.steps ? await import(pathToFileURL(resolve(opt.steps))) : {};
if (steps.init) await page.addInitScript(`window.__fakeInit = ${steps.init.toString()};`);
await page.goto("http://ref.test/test.html");
await page.getByRole("navigation").first().waitFor({ timeout: 10000 }).catch(() => {});
await page.waitForTimeout(500);
if (opt.view) await page.getByRole("navigation").getByRole("button", { name: opt.view, exact: true }).first().click();
if (steps.default) await steps.default(page);
await page.waitForTimeout(400);
await page.screenshot({ path: out });
for (const sel of opt.boxes) {
  const rows = await page.$$eval(sel, (els) => els.slice(0, 60).map((e) => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return [e.tagName.toLowerCase() + (e.dataset.testid ? `[${e.dataset.testid}]` : e.className && typeof e.className === "string" ? "." + e.className.split(" ")[0] : ""),
      [r.x, r.y, r.width, r.height].map((n) => +n.toFixed(1)).join(","), `${s.fontSize}/${s.fontWeight}/${s.lineHeight} ${s.fontFamily.split(",")[0]}`, `color ${s.color} bg ${s.backgroundColor}`,
      `pad ${s.padding} border ${s.borderWidth} ${s.borderColor} radius ${s.borderRadius} gap ${s.gap}`, JSON.stringify((e.textContent ?? "").trim().slice(0, 60))].join(" | ");
  }));
  console.log(`# ${sel}: ${rows.length}`); for (const r of rows) console.log(r);
}
await browser.close();
