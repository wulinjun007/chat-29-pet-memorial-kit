import { chromium } from "playwright-core";
const b = await chromium.launch({ executablePath: process.env.HOME + "/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome" });
const p = await (await b.newContext({ viewport: { width: 1280, height: 900 } })).newPage(); await p.goto(process.argv[2], { waitUntil: "networkidle" });
await p.locator("#s03 .tw").screenshot({ path: "/tmp/w2930_tbl.png" });
await p.click("#tab-b"); await p.click("#b-asample"); await p.locator("#tool").screenshot({ path: "/tmp/w2930_album.png" });
await p.click("#tab-c"); await p.locator("#pane-c").screenshot({ path: "/tmp/w2930_src.png" });
const m = await (await b.newContext({ viewport: { width: 390, height: 844 } })).newPage(); await m.goto(process.argv[2], { waitUntil: "networkidle" });
await m.locator("#s03").screenshot({ path: "/tmp/w2930_m03.png" });
await b.close();
