// t3：resvg-js 把纪念卡 SVG 渲染成 300 dpi PNG；pdf-lib 把两张竖版卡拼到 A4 横版带裁切线的印刷 PDF
const { Resvg } = require("@resvg/resvg-js"); const { PDFDocument, rgb } = require("pdf-lib");
const PM = require("../lib/core.js"); const SETS = require("../data/sets.json"); const fs = require("fs");
(async () => {
  const out = __dirname + "/out"; fs.mkdirSync(out, { recursive: true });
  const res = { resvg: [], pdf: {} };
  const pick = [["P01", "v"], ["P02", "h"], ["P03", "sq"], ["P30", "spread"]];
  const pngs = {};
  for (const [id, lay] of pick) {
    const set = SETS.find(s => s.id === id); const card = PM.cardSVG({ set, layout: lay, emotion: "温暖", vars: { 名字: "团子", 日期: "2019年5月3日" } });
    const L = PM.LAYOUTS[lay]; const px = Math.round(L.w / 25.4 * 300);
    const r = new Resvg(card.svg, { fitTo: { mode: "width", value: px }, font: { loadSystemFonts: true, defaultFontFamily: "Noto Sans CJK SC" } });
    const img = r.render(); const png = img.asPng(); pngs[id] = png; fs.writeFileSync(out + "/" + id + "-" + lay + ".png", png);
    // 文字框内的深色像素（墨色）占比，证明中文确实画出来了
    const px4 = img.pixels, W = img.width, H = img.height, k = W / L.w; let ink = 0, tot = 0;
    const [tx, ty, tw, th] = L.txt; for (let y = Math.floor(ty * k); y < Math.floor((ty + th) * k); y += 2) for (let x = Math.floor(tx * k); x < Math.floor((tx + tw) * k); x += 2) { const i = (y * W + x) * 4; tot++; if (px4[i] + px4[i + 1] + px4[i + 2] < 300) ink++; }
    res.resvg.push({ id, layout: lay, width: W, height: H, expectW: px, expectH: Math.round(L.h / 25.4 * 300), inkRatio: +(ink / tot).toFixed(4), lines: card.lines });
  }
  const pdf = await PDFDocument.create(); const mm = v => v / 25.4 * 72;
  const page = pdf.addPage([mm(297), mm(210)]);
  const pos = [[38.5, 31], [158.5, 31]];
  for (const [i, id] of ["P01", "P01"].entries()) {
    const im = await pdf.embedPng(pngs[id]); const [x, y] = pos[i];
    page.drawImage(im, { x: mm(x), y: mm(y), width: mm(100), height: mm(148) });
    for (const [cx, cy] of [[x, y], [x + 100, y], [x, y + 148], [x + 100, y + 148]]) {
      page.drawLine({ start: { x: mm(cx - 8), y: mm(cy) }, end: { x: mm(cx - 2), y: mm(cy) }, thickness: 0.25, color: rgb(0, 0, 0) });
      page.drawLine({ start: { x: mm(cx + 2), y: mm(cy) }, end: { x: mm(cx + 8), y: mm(cy) }, thickness: 0.25, color: rgb(0, 0, 0) });
      page.drawLine({ start: { x: mm(cx), y: mm(cy - 8) }, end: { x: mm(cx), y: mm(cy - 2) }, thickness: 0.25, color: rgb(0, 0, 0) });
      page.drawLine({ start: { x: mm(cx), y: mm(cy + 2) }, end: { x: mm(cx), y: mm(cy + 8) }, thickness: 0.25, color: rgb(0, 0, 0) });
    }
  }
  pdf.setTitle("纪念卡印刷拼版（构造示例）"); const bytes = await pdf.save(); fs.writeFileSync(out + "/print-A4.pdf", bytes);
  const back = await PDFDocument.load(bytes); const pg = back.getPage(0); const { width, height } = pg.getSize();
  res.pdf = { pages: back.getPageCount(), widthPt: +width.toFixed(2), heightPt: +height.toFixed(2), expect: "841.89×595.28 pt（A4 横）", bytes: bytes.length, cards: 2, cropMarks: 16 };
  res.versions = { "@resvg/resvg-js": require("@resvg/resvg-js/package.json").version, "pdf-lib": require("pdf-lib/package.json").version };
  fs.writeFileSync(__dirname + "/t3_render_print.json", JSON.stringify(res, null, 1)); console.log(JSON.stringify(res));
})();
