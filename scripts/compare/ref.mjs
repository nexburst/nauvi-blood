// The views of the original to put beside ours, on its own fake backend: VIEW=NAME, as a --steps file of scripts/ref.mjs.
const view = process.env.VIEW;
const rich = (cluster) => {
  cluster.settings.image_security = { ...cluster.settings.image_security, enabled: true };
  cluster.settings.favourites = ["staging"];
};
export const init = { toString: () => rich.toString() };
const pod = "web-1";
const LOG = ['{"level":"info","msg":"listening on :8080"}', '{"level":"error","msg":"payment failed","order":42}', 'level=warn msg="slow upstream" ms=1200', "level=info msg=ok", "plain line without a level",
  ...Array.from({ length: 40 }, (_, i) => `2026-11-28T10:00:${String(i).padStart(2, "0")}Z GET /item/${i} 200 in ${i * 3}ms`)];
const menu = async (p, row, item) => {
  await p.locator("tr,[role=row]").filter({ hasText: row }).first().click({ button: "right" });
  await p.waitForTimeout(300);
  if (item) await p.getByRole("menu").getByRole("menuitem", { name: item, exact: true }).click();
  await p.waitForTimeout(600);
};
const forward = async (p) => {
  await menu(p, "api", "Port forward…");
  await p.getByTestId("forward-dialog").getByLabel("Local port").fill("19080");
};
const steps = {
  "01-overview": null, "02-workloads": null, "03-applications": null, "04-pods": null,
  "05-row-menu": (p) => menu(p, pod),
  "06-details": (p) => p.getByText(pod, { exact: true }).first().click(),
  "07-yaml": async (p) => { await steps["06-details"](p); await p.getByRole("tab", { name: "YAML" }).click(); await p.locator(".cm-content").waitFor(); },
  "08-logs": async (p) => { await menu(p, pod, "Logs"); await p.evaluate((x) => window.__fake.emitLogLines(x), LOG); },
  "09-terminal": async (p) => { await menu(p, pod, "Shell"); await p.evaluate(() => window.__fake.emitExecOutput("exec-1", "/ # printf ...\r\n\x1b[31mred \x1b[1;32mbold green \x1b[0;44mon blue\x1b[0m \x1b[38;5;208m208\x1b[0m\r\n/ # ")); },
  "10-forward-dialog": forward,
  "11-port-forwards": async (p) => { await forward(p); await p.getByTestId("forward-confirm").click(); await p.waitForTimeout(600); await p.getByRole("navigation").getByText("Port Forwards", { exact: true }).click(); },
  "12-helm-release": (p) => p.getByTestId("helm-row").filter({ hasText: "web" }).click(),
  "13-image-security": null,
  "14-catalog": (p) => p.getByRole("button", { name: "Cluster catalog" }).click(),
  "15-settings": (p) => p.keyboard.press("Meta+,"),
  "16-palette": (p) => p.keyboard.press("Meta+k"),
  "17-delete": (p) => menu(p, "web", "Delete"),
  "18-create": (p) => p.getByRole("button", { name: "+ Create" }).click(),
};
const kind = { "01-overview": "Overview", "02-workloads": "Workloads overview", "03-applications": "Applications", "10-forward-dialog": "Services", "11-port-forwards": "Services", "12-helm-release": "Releases",
  "13-image-security": "Image security", "17-delete": "Deployments", "18-create": "Deployments" };
export default async (p) => {
  p.setDefaultTimeout(5000);
  await p.getByRole("navigation").getByRole("button", { name: kind[view] ?? "Pods" }).first().click();
  await p.waitForTimeout(500);
  if (steps[view]) await steps[view](p);
  await p.waitForTimeout(500);
};
