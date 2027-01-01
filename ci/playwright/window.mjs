// CI only: screenshot the whole browser window (tabs, toolbar, page) with one theme, unedited.
//   xvfb-run -s "-screen 0 1280x800x24" node window.mjs <theme folder> <output folder>
// Writes window-new-tab.png and window-page.png. Needs ImageMagick's import.

import { chromium } from "playwright";
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const [theme, out] = process.argv.slice(2).map((p) => resolve(p));
mkdirSync(out, { recursive: true });
const profile = mkdtempSync(join(tmpdir(), "lumen-window-"));
const context = await chromium.launchPersistentContext(profile, {
    channel: "chromium",
    headless: false,
    viewport: null,
    colorScheme: "dark",
    ignoreDefaultArgs: ["--enable-automation"],
    args: [
        `--disable-extensions-except=${theme}`, `--load-extension=${theme}`, "--no-first-run", "--test-type",
        "--window-position=0,0", "--window-size=1280,800",
    ],
});
const shoot = async (page, name) => {
    await page.bringToFront();
    await page.waitForTimeout(2000);
    execFileSync("import", ["-window", "root", join(out, name)]);
};
try {
    const tab = context.pages()[0] ?? (await context.newPage());
    await tab.goto("chrome://new-tab-page/", { waitUntil: "load" });
    const page = await context.newPage();
    const online = await page
        .goto("https://luminare.tech/open-source/lumen-chrome-theme/", { waitUntil: "load", timeout: 20000 })
        .then((answer) => answer?.ok() ?? false, () => false);
    if (online) await shoot(page, "window-page.png");
    else console.log("::warning::the project page did not load; window-page.png is skipped");
    await shoot(tab, "window-new-tab.png");
} finally {
    await context.close();
    rmSync(profile, { recursive: true, force: true });
}
