/* 纪念卡核心：填词、折行、排版、SVG 输出、相册对齐排版。浏览器与 node 共用。
   相册排版移植自 flickr/justified-layout（MIT）的思路：目标行高 ± 容差决定一行放几张，行高夹在 0.5–2 倍目标之间，最后一行沿用上一行高度靠左。 */
(function (root) {
  "use strict";
  var VARS = ["名字", "日期", "习惯"];
  var LAYOUTS = {
    v: { name: "竖版明信片", w: 100, h: 148, img: [6, 6, 88, 84], txt: [8, 96, 84, 38], foot: [8, 141] },
    h: { name: "横版卡", w: 148, h: 100, img: [6, 6, 86, 88], txt: [98, 12, 44, 70], foot: [98, 93] },
    sq: { name: "方形卡", w: 120, h: 120, img: [6, 6, 108, 70], txt: [9, 82, 102, 26], foot: [9, 114] },
    spread: { name: "相册对页", w: 297, h: 210, img: [10, 10, 128.5, 190], txt: [168.5, 40, 110, 120], foot: [168.5, 196] }
  };
  var PALETTES = {
    cream: { name: "奶白", bg: "#f7f2e6", ink: "#3b2e24", accent: "#b0656e", guide: "#c9bfa9", photoBg: "#ece5d3" },
    sage: { name: "雾绿", bg: "#eef1e6", ink: "#2f3a2a", accent: "#6f7f4f", guide: "#b7c0a6", photoBg: "#dfe5d3" },
    dusk: { name: "暮褐", bg: "#f1e8e2", ink: "#3a2a26", accent: "#8a5a44", guide: "#cdb8ab", photoBg: "#e6d8cf" }
  };
  var EMO_PALETTE = { "温暖": "cream", "怀旧": "dusk", "欣慰": "sage" };
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function cleanVar(v, max) { return String(v == null ? "" : v).replace(/[\u0000-\u001f<>{}]/g, "").trim().slice(0, max || 12); }
  function fill(text, vars) {
    vars = vars || {};
    return String(text).replace(/\{(名字|日期|习惯)\}/g, function (m, k) { var v = cleanVar(vars[k], k === "习惯" ? 14 : 12); return v ? v : m; });
  }
  function leftovers(text) { var m = String(text).match(/\{(名字|日期|习惯)\}/g); return m ? m.map(function (x) { return x.slice(1, -1); }) : []; }
  function cw(c) { return /[\u0000-\u00ff]/.test(c) ? 0.55 : 1; }
  var NO_START = "，。、！？；：”’）》」』…·,.!?;:)";
  function wrap(text, maxEm) {
    var lines = [], cur = "", w = 0, chars = Array.from(String(text));
    for (var i = 0; i < chars.length; i++) {
      var c = chars[i], x = cw(c);
      if (w + x > maxEm + 1e-9 && cur) {
        if (NO_START.indexOf(c) >= 0) { cur += c; lines.push(cur); cur = ""; w = 0; continue; }
        lines.push(cur); cur = ""; w = 0;
      }
      cur += c; w += x;
    }
    if (cur) lines.push(cur);
    return lines;
  }
  var SIZES = [6.2, 5.6, 5, 4.6, 4.2, 3.8];
  function fitText(text, box, scale) {
    scale = scale || 1;
    for (var i = 0; i < SIZES.length; i++) {
      var fs = SIZES[i] * scale, lh = fs * 1.6, maxEm = Math.floor(box[2] / fs * 100) / 100;
      var lines = wrap(text, maxEm);
      if (lines.length * lh <= box[3] + 1e-9) return { size: fs, lh: lh, lines: lines, ok: true };
    }
    var fs2 = SIZES[SIZES.length - 1] * scale;
    return { size: fs2, lh: fs2 * 1.6, lines: wrap(text, box[2] / fs2), ok: false };
  }
  var FONT = "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC','Microsoft YaHei',sans-serif";
  function guideSVG(L, set, P) {
    var b = L.img, o = [];
    o.push('<rect x="' + b[0] + '" y="' + b[1] + '" width="' + b[2] + '" height="' + b[3] + '" fill="' + P.photoBg + '"/>');
    for (var k = 1; k < 3; k++) {
      var gx = b[0] + b[2] * k / 3, gy = b[1] + b[3] * k / 3;
      o.push('<line x1="' + gx.toFixed(2) + '" y1="' + b[1] + '" x2="' + gx.toFixed(2) + '" y2="' + (b[1] + b[3]) + '" stroke="' + P.guide + '" stroke-width="0.3" stroke-dasharray="1.5 1.5"/>');
      o.push('<line x1="' + b[0] + '" y1="' + gy.toFixed(2) + '" x2="' + (b[0] + b[2]) + '" y2="' + gy.toFixed(2) + '" stroke="' + P.guide + '" stroke-width="0.3" stroke-dasharray="1.5 1.5"/>');
    }
    var fx = b[0] + b[2] * set.focus[0], fy = b[1] + b[3] * set.focus[1], r = Math.min(b[2], b[3]) * 0.16;
    o.push('<ellipse cx="' + fx.toFixed(2) + '" cy="' + fy.toFixed(2) + '" rx="' + (r * 1.3).toFixed(2) + '" ry="' + r.toFixed(2) + '" fill="none" stroke="' + P.accent + '" stroke-width="0.6"/>');
    o.push('<text x="' + fx.toFixed(2) + '" y="' + (fy + 1.2).toFixed(2) + '" font-size="3" text-anchor="middle" fill="' + P.accent + '" font-family="' + FONT + '">主体</text>');
    var cap = wrap("构图：" + set.comp, b[2] / 2.6 - 2).slice(0, 4);
    cap.forEach(function (ln, i) { o.push('<text x="' + (b[0] + 2.5) + '" y="' + (b[1] + 5 + i * 3.6).toFixed(2) + '" font-size="2.6" fill="' + P.ink + '" fill-opacity="0.75" font-family="' + FONT + '">' + esc(ln) + '</text>'); });
    return o.join("");
  }
  function cardSVG(o) {
    var set = o.set, L = LAYOUTS[o.layout || set.layout], P = PALETTES[o.palette || EMO_PALETTE[o.emotion] || "cream"];
    var ei = Math.max(0, ["温暖", "怀旧", "欣慰"].indexOf(o.emotion || "温暖"));
    var text = fill(set.texts[ei], o.vars);
    var t = fitText(text, L.txt, L.w > 200 ? 1.15 : 1);
    var out = ['<svg xmlns="http://www.w3.org/2000/svg" width="' + L.w + 'mm" height="' + L.h + 'mm" viewBox="0 0 ' + L.w + ' ' + L.h + '" data-set="' + set.id + '" data-layout="' + (o.layout || set.layout) + '">',
      '<title>' + esc(set.id + " " + set.title + "（" + (o.emotion || "温暖") + "）") + '</title>',
      '<rect width="' + L.w + '" height="' + L.h + '" fill="' + P.bg + '"/>'];
    var b = L.img;
    if (o.photo) {
      out.push('<defs><clipPath id="ph"><rect x="' + b[0] + '" y="' + b[1] + '" width="' + b[2] + '" height="' + b[3] + '"/></clipPath></defs>');
      out.push('<image href="' + esc(o.photo) + '" x="' + b[0] + '" y="' + b[1] + '" width="' + b[2] + '" height="' + b[3] + '" preserveAspectRatio="xMidYMid slice" clip-path="url(#ph)"/>');
    } else out.push('<g id="composition-guide">' + guideSVG(L, set, P) + '</g>');
    if (L === LAYOUTS.spread) out.push('<line x1="148.5" y1="0" x2="148.5" y2="210" stroke="' + P.guide + '" stroke-width="0.4"/>');
    var ty = L.txt[1] + t.size;
    out.push('<g id="memorial-text" font-family="' + FONT + '" fill="' + P.ink + '" font-size="' + t.size + '">');
    t.lines.forEach(function (ln, i) { out.push('<text x="' + L.txt[0] + '" y="' + (ty + i * t.lh).toFixed(2) + '">' + esc(ln) + '</text>'); });
    out.push('</g>');
    var foot = (o.photo ? "照片由使用者提供并确认有权使用" : "构图草图 · 可替换为已授权照片") + " · " + set.id;
    out.push('<text x="' + L.foot[0] + '" y="' + L.foot[1] + '" font-size="2.4" fill="' + P.accent + '" font-family="' + FONT + '">' + esc(foot) + '</text>');
    out.push('</svg>');
    return { svg: out.join(""), text: text, left: leftovers(text), fit: t.ok, size: t.size, lines: t.lines.length };
  }
  /* 相册对齐排版 */
  function justify(ars, cfg) {
    cfg = Object.assign({ width: 1060, pad: 10, gap: 10, target: 320, tol: 0.25 }, cfg || {});
    var inner = cfg.width - 2 * cfg.pad, top = cfg.pad, rows = [], boxes = [], cur = [];
    var minAR = inner / cfg.target * (1 - cfg.tol), maxAR = inner / cfg.target * (1 + cfg.tol);
    function place(items, h, justifyRow) {
      var clamped = Math.max(0.5 * cfg.target, Math.min(h, 2 * cfg.target));
      var avail = inner - (items.length - 1) * cfg.gap, ratio = clamped === h ? 1 : (avail / clamped) / (avail / h);
      var x = cfg.pad, row = [];
      items.forEach(function (ar) { var bw = ar * clamped * ratio; row.push({ top: top, left: x, width: bw, height: clamped, aspectRatio: ar }); x += bw + cfg.gap; });
      if (justifyRow) {
        var used = x - cfg.gap - cfg.pad, per = (used - inner) / row.length, acc = row.map(function (_, i) { return Math.round((i + 1) * per); });
        if (row.length === 1) row[0].width -= Math.round(per);
        else row.forEach(function (bx, i) { if (i > 0) { bx.left -= acc[i - 1]; bx.width -= acc[i] - acc[i - 1]; } else bx.width -= acc[0]; });
      }
      rows.push({ height: clamped, n: row.length }); boxes = boxes.concat(row); top += clamped + cfg.gap;
    }
    var sum = function (a) { return a.reduce(function (s, x) { return s + x; }, 0); };
    for (var i = 0; i < ars.length; i++) {
      var ar = ars[i], next = cur.concat(ar), availN = inner - (next.length - 1) * cfg.gap, s = sum(next);
      if (s < minAR) { cur = next; continue; }
      if (s > maxAR) {
        if (!cur.length) { place(next, availN / s, true); cur = []; continue; }
        var availP = inner - (cur.length - 1) * cfg.gap, sp = sum(cur);
        if (Math.abs(s - availN / cfg.target) > Math.abs(sp - availP / cfg.target)) { place(cur, availP / sp, true); cur = []; i--; continue; }
        place(next, availN / s, true); cur = []; continue;
      }
      place(next, availN / s, true); cur = [];
    }
    if (cur.length) place(cur, rows.length ? rows[rows.length - 1].height : cfg.target, false);
    return { containerHeight: top - cfg.gap + cfg.pad, boxes: boxes, rows: rows.length, widows: cur.length };
  }
  function albumSVG(items, o) {
    o = o || {};
    var W = 297, H = 210, pad = 10, P = PALETTES[o.palette || "cream"];
    var target = o.target || 52;
    var lay = justify(items.map(function (x) { return x.ar; }), { width: W, pad: pad, gap: 4, target: target, tol: 0.25 });
    var scale = 1;
    if (lay.containerHeight > H - 14) scale = (H - 14 - pad) / (lay.containerHeight - pad);
    var out = ['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210"><title>相册页</title><rect width="297" height="210" fill="' + P.bg + '"/>'];
    lay.boxes.forEach(function (bx, i) {
      var it = items[i], x = pad + (bx.left - pad) * scale, y = pad + (bx.top - pad) * scale, w = bx.width * scale, h = bx.height * scale;
      if (it.src) out.push('<image href="' + esc(it.src) + '" x="' + x.toFixed(2) + '" y="' + y.toFixed(2) + '" width="' + w.toFixed(2) + '" height="' + h.toFixed(2) + '" preserveAspectRatio="xMidYMid slice"/>');
      else out.push('<rect x="' + x.toFixed(2) + '" y="' + y.toFixed(2) + '" width="' + w.toFixed(2) + '" height="' + h.toFixed(2) + '" fill="' + P.photoBg + '" stroke="' + P.guide + '" stroke-width="0.3"/>');
      if (it.cap) out.push('<text x="' + (x + 1.5).toFixed(2) + '" y="' + (y + h - 2).toFixed(2) + '" font-size="2.8" fill="' + P.ink + '" font-family="' + FONT + '">' + esc(String(it.cap).slice(0, 16)) + '</text>');
    });
    if (o.title) out.push('<text x="' + pad + '" y="' + (H - 5) + '" font-size="4" fill="' + P.ink + '" font-family="' + FONT + '">' + esc(String(o.title).slice(0, 40)) + '</text>');
    out.push('</svg>');
    return { svg: out.join(""), rows: lay.rows, scale: scale, layout: lay };
  }
  function hasExif(bytes) { // 在 JPEG 的 APP1 段里找 "Exif\0\0"
    var b = bytes; if (!(b[0] === 0xFF && b[1] === 0xD8)) return false;
    var i = 2;
    while (i + 4 < b.length) {
      if (b[i] !== 0xFF) return false;
      var mk = b[i + 1], len = (b[i + 2] << 8) | b[i + 3];
      if (mk === 0xE1 && b[i + 4] === 0x45 && b[i + 5] === 0x78 && b[i + 6] === 0x69 && b[i + 7] === 0x66) return true;
      if (mk === 0xDA) return false;
      i += 2 + len;
    }
    return false;
  }
  function toMarkdown(sets) {
    var o = ["# 宠物纪念内容 · 30 套源文件", "", "本站原创文字与构图说明，宠物均为虚构；占位符 {名字} {日期} {习惯} 由使用者替换。", ""];
    sets.forEach(function (s) {
      o.push("## " + s.id + " " + s.title + "（" + s.theme + "）", "", "- 构图：" + s.comp, "- 默认版式：" + LAYOUTS[s.layout].name, "- 温暖：" + s.texts[0], "- 怀旧：" + s.texts[1], "- 欣慰：" + s.texts[2], "");
    });
    return o.join("\n");
  }
  var API = { VARS: VARS, LAYOUTS: LAYOUTS, PALETTES: PALETTES, EMO_PALETTE: EMO_PALETTE, esc: esc, fill: fill, leftovers: leftovers, wrap: wrap, fitText: fitText, cardSVG: cardSVG, justify: justify, albumSVG: albumSVG, hasExif: hasExif, toMarkdown: toMarkdown };
  if (typeof module !== "undefined" && module.exports) module.exports = API; else root.PM = API;
})(this);
