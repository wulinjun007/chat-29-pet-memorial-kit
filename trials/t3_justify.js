// t3：本站相册排版 vs flickr/justified-layout 4.1.0，同一输入逐框比较
const lib = require("justified-layout"); const PM = require("../lib/core.js"); const fs = require("fs");
let seed = 20261217; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const cases = [];
for (let c = 0; c < 200; c++) { const n = 1 + Math.floor(rnd() * 24); const ars = Array.from({ length: n }, () => +[0.5625, 0.75, 1, 1.333, 1.5, 1.778, 0.667, 2.4][Math.floor(rnd() * 8)]); const cfg = { width: [297, 600, 1060][c % 3], pad: 10, gap: [4, 10][c % 2], target: [52, 120, 320][c % 3], tol: 0.25 }; cases.push({ ars, cfg }); }
let boxes = 0, maxd = 0, rowsSame = 0;
for (const { ars, cfg } of cases) {
  const a = lib(ars, { containerWidth: cfg.width, containerPadding: cfg.pad, boxSpacing: cfg.gap, targetRowHeight: cfg.target, targetRowHeightTolerance: cfg.tol });
  const b = PM.justify(ars, cfg);
  if (a.boxes.length !== b.boxes.length) throw new Error("box count");
  a.boxes.forEach((x, i) => { const y = b.boxes[i]; boxes++; for (const k of ["top", "left", "width", "height"]) maxd = Math.max(maxd, Math.abs(x[k] - y[k])); });
  if (Math.abs(a.containerHeight - b.containerHeight) < 1e-6) rowsSame++;
}
const res = { cases: cases.length, boxes, maxAbsDiff: maxd, containerHeightSame: rowsSame, lib: "justified-layout 4.1.0" };
fs.writeFileSync(__dirname + "/t3_justify.json", JSON.stringify(res, null, 1)); console.log(JSON.stringify(res));
