// t5：页面与纪念卡工作台检查。node t5_page.mjs <baseUrl> <out.json> [shotDir]
// 浏览器：环境变量 PM_CHROME 指定可执行文件；不指定时依次找 Playwright 缓存里的 Chromium（macOS arm64 / Linux x64）。
import { chromium } from "playwright-core"; import fs from "node:fs"; import { createRequire } from "node:module"; import { execFileSync } from "node:child_process";
const require = createRequire(import.meta.url); const PM = require("../lib/core.js");
const base = process.argv[2] || "http://127.0.0.1:47129/"; const outF = process.argv[3] || "t5_result.json"; const shots = process.argv[4];
const photo = new URL("./exif-gps-sample.jpg", import.meta.url).pathname;
if (!fs.existsSync(photo)) execFileSync("python3", [new URL("./make_exif_sample.py", import.meta.url).pathname]);
const CHROME = [process.env.PM_CHROME, process.env.HOME + "/Library/Caches/ms-playwright/chromium-1259/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing", process.env.HOME + "/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"].filter(Boolean).find(p => fs.existsSync(p));
if (!CHROME) { console.error("找不到 Chromium：请设置环境变量 PM_CHROME 指向浏览器可执行文件"); process.exit(2); }
const browser = await chromium.launch({ executablePath: CHROME });
const checks = []; const ok = (name, cond, detail) => checks.push({ name, ok: !!cond, detail: detail === undefined ? "" : String(detail) });
const host = new URL(base).host;
async function open(w, h) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, acceptDownloads: true, locale: "zh-CN", timezoneId: "Asia/Shanghai" }); const p = await ctx.newPage();
  const errs = [], ext = [], bad = [];
  p.on("pageerror", e => errs.push(e.message)); p.on("request", q => { const u = new URL(q.url()); if (!["data:", "blob:"].includes(u.protocol) && u.host !== host) ext.push(q.url()); });
  p.on("response", r => { if (r.status() >= 400 && !r.url().endsWith("favicon.ico")) bad.push(r.status() + " " + r.url()); });
  await p.goto(base, { waitUntil: "networkidle" }); await p.waitForSelector("#c-prev svg");
  return { ctx, p, errs, ext, bad };
}
async function down(p, sel) { const [d] = await Promise.all([p.waitForEvent("download"), p.click(sel)]); const buf = fs.readFileSync(await d.path()); return { name: d.suggestedFilename(), text: buf.toString("utf8"), size: buf.length }; }
const A = await open(1280, 900); const p = A.p;
ok("打开即有卡片预览，默认是构图草图", await p.$("#c-prev svg #composition-guide"));
await p.fill("#v-name", "豆包"); ok("改名字，预览文字跟着变", (await p.textContent("#c-prev svg #memorial-text")).includes("豆包"));
await p.selectOption("#c-emo", "怀旧"); const s2 = await p.innerHTML("#c-prev");
ok("切到「怀旧」：文字换版本，底色换成暮褐", s2.includes("#f1e8e2") && (await p.textContent("#c-prev svg #memorial-text")).includes("椅子"), "");
await p.selectOption("#c-lay", "h"); ok("切到横版卡 148×100", (await p.getAttribute("#c-prev svg", "data-layout")) === "h");
await p.selectOption("#c-lay", ""); await p.selectOption("#c-set", "P07"); await p.selectOption("#c-emo", "温暖"); await p.fill("#v-date", "");
ok("没填 {日期} 时提示占位符没填", (await p.textContent("#c-msg")).includes("日期"), (await p.textContent("#c-msg")).slice(0, 40));
await p.fill("#v-date", "2019年5月3日"); ok("填上日期后提示消失、显示可以下载", (await p.textContent("#c-msg")).includes("可以下载"));
const sv = await down(p, "#b-svg"); ok("下载 SVG：文件名带编号和情绪，内容是可编辑的 <text>", /^memorial-P07-温暖-v\.svg$/.test(sv.name) && sv.text.includes("<text") && sv.text.includes("豆包") && sv.text.startsWith("<?xml"), sv.name);
const js = await down(p, "#b-json"); const jo = JSON.parse(js.text); ok("下载这套 JSON：含填好的文字", jo.set.id === "P07" && jo.filledText.includes("豆包") && jo.unfilled.length === 0, js.name);
const png = await down(p, "#b-png"); ok("下载 PNG（300 dpi）", png.name.endsWith(".png") && png.size > 20000, png.name + " " + png.size + "B");
await p.setInputFiles("#c-photo", photo); await p.waitForFunction(() => /使用权|EXIF/.test(document.querySelector("#c-msg").textContent));
ok("放了照片但没勾使用权：提示，并且仍用草图", (await p.textContent("#c-msg")).includes("使用权") && !(await p.$("#c-prev svg image")));
await p.check("#c-rights"); await p.waitForSelector("#c-prev svg image");
const href = await p.getAttribute("#c-prev svg image", "href"); const bytes = Buffer.from(href.split(",")[1], "base64");
ok("勾选后照片进卡片，且原图的 EXIF（含 GPS）已去掉", PM.hasExif(fs.readFileSync(photo)) && !PM.hasExif(bytes) && href.startsWith("data:image/jpeg"), "原图 EXIF=" + PM.hasExif(fs.readFileSync(photo)) + "，卡片里=" + PM.hasExif(bytes));
ok("提示里说明去掉了拍摄信息", (await p.textContent("#c-msg")).includes("EXIF"));
await p.click("#b-nophoto"); ok("去掉照片后回到构图草图", !!(await p.$("#c-prev svg #composition-guide")));
await p.reload({ waitUntil: "networkidle" }); await p.waitForSelector("#c-prev svg"); ok("刷新后名字和所选套数还在（只存本机）", (await p.inputValue("#v-name")) === "豆包" && (await p.inputValue("#c-set")) === "P07");
await p.focus("#tab-a"); await p.keyboard.press("ArrowRight"); ok("方向键能切换标签页", await p.isVisible("#pane-b") && (await p.evaluate(() => document.activeElement.id)) === "tab-b");
ok("相册页一开始是空状态，下载按钮不可用", (await p.textContent("#a-prev")).includes("还没有照片") && await p.isDisabled("#b-asvg"));
await p.click("#b-asample"); await p.waitForSelector("#a-prev svg"); const rects = (await p.$$("#a-prev svg rect")).length - 1; const m1 = await p.textContent("#a-msg");
ok("用 12 个空白框试排：12 个框、多行", rects === 12 && /12 张排成 \d 行/.test(m1), m1);
await p.fill("#a-title", "豆包的第三年"); await p.$eval("#a-target", e => { e.value = "80"; e.dispatchEvent(new Event("input", { bubbles: true })); }); const m2 = await p.textContent("#a-msg");
ok("调高目标行高，行数随之变化", m1 !== m2, m2);
const al = await down(p, "#b-asvg"); ok("下载相册页 SVG（A4 横版）", al.name === "album-page.svg" && al.text.includes('width="297mm"') && al.text.includes("豆包的第三年"));
await p.click("#tab-c"); const n30 = (await p.$$("#s-body tr")).length; ok("源文件列表 30 套", n30 === 30, n30);
await p.selectOption("#s-theme", "告别"); ok("按主题筛「告别」剩 6 套", (await p.$$("#s-body tr")).length === 6);
await p.selectOption("#s-theme", ""); await p.fill("#s-q", "雪"); const ns = (await p.$$("#s-body tr")).length; ok("搜索「雪」能找到", ns >= 1 && ns < 30, ns);
await p.click("#s-body tr button"); ok("「用这套做卡」跳回纪念卡并选中这一套", await p.isVisible("#pane-a") && (await p.inputValue("#c-set")) === "P09");
await p.click("#tab-c"); const md = await down(p, "#b-md"); ok("下载全部 Markdown：30 个标题", (md.text.match(/^## P\d\d/gm) || []).length === 30, md.name);
await p.click("#tab-a");
const secs = await p.$$eval("main > section", s => s.map(x => x.id)); ok("验证只在最后一节 #verify", secs[secs.length - 1] === "verify" && secs.filter(x => x === "verify").length === 1 && secs.length === 10, secs.join(","));
const body = await p.textContent("body"); ok("页面标注「AI 生成」和「来源：用户 Grok 对话，未独立核验」", (body.match(/AI 生成/g) || []).length >= 2 && body.includes("来源：用户 Grok 对话，未独立核验"));
if (shots) { fs.mkdirSync(shots, { recursive: true }); await p.screenshot({ path: shots + "/01-top.png" }); await p.locator("#tool").screenshot({ path: shots + "/02-tool.png" }); await p.locator("#s03").screenshot({ path: shots + "/03-repos.png" }); }
await p.evaluate(() => { document.querySelectorAll("img").forEach(i => i.loading = "eager"); window.scrollTo(0, document.body.scrollHeight); }); await p.waitForTimeout(1500);
const badImg = await p.$$eval("img", els => els.filter(e => !e.complete || e.naturalWidth === 0).map(e => e.getAttribute("src")));
ok("全部图片加载成功", badImg.length === 0, (await p.$$("img")).length + " 张" + (badImg.length ? "，失败：" + badImg.join(",") : ""));
await p.addScriptTag({ path: new URL("./node_modules/axe-core/axe.min.js", import.meta.url).pathname });
const ax = await p.evaluate(async () => { const r = await axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa"] } }); return { v: r.violations.map(v => v.id + "(" + v.nodes.length + ")"), d: r.violations.flatMap(v => v.nodes.slice(0, 3).map(n => n.target.join(" ") + " " + (n.any[0]?.message || "").slice(0, 90))), passes: r.passes.length }; });
ok("axe（WCAG 2.1 AA）0 项违规", ax.v.length === 0, ax.v.length ? ax.v.join(",") + " :: " + ax.d.join(" || ") : "通过 " + ax.passes + " 条规则");
ok("没有 JS 报错", A.errs.length === 0, A.errs.join(" | "));
ok("不请求外部资源", A.ext.length === 0, A.ext.slice(0, 3).join(" "));
ok("没有 4xx/5xx", A.bad.length === 0, A.bad.slice(0, 3).join(" "));
const M = await open(390, 844); const ov = await M.p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok("手机宽 390px 无横向溢出", ov <= 0, ov + "px");
if (shots) { await M.p.screenshot({ path: shots + "/04-mobile.png" }); await M.p.locator("#tool").screenshot({ path: shots + "/05-mobile-tool.png" }); }
await browser.close();
const passed = checks.filter(c => c.ok).length;
fs.writeFileSync(outF, JSON.stringify({ base, at: new Date().toISOString(), passed, total: checks.length, checks }, null, 1));
console.log(passed + "/" + checks.length); checks.filter(c => !c.ok).forEach(c => console.log("FAIL", c.name, c.detail));
