(function () {
  "use strict";
  var PM = window.PM, SETS = window.PM_SETS, $ = function (s) { return document.querySelector(s); };
  var KEY = "pm29-card";
  var state = { photo: null, album: [] };
  function dl(name, text, type) { var b = new Blob([text], { type: type || "text/plain;charset=utf-8" }); var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
  function li(ul, items) { ul.innerHTML = ""; items.forEach(function (m) { var e = document.createElement("li"); e.className = m[0]; e.textContent = m[1]; ul.appendChild(e); }); }
  /* tabs */
  var tabs = ["a", "b", "c"];
  function show(k) { tabs.forEach(function (t) { var on = t === k; $("#tab-" + t).setAttribute("aria-selected", on); $("#tab-" + t).tabIndex = on ? 0 : -1; $("#pane-" + t).hidden = !on; }); }
  tabs.forEach(function (t, i) { var b = $("#tab-" + t); b.addEventListener("click", function () { show(t); }); b.addEventListener("keydown", function (e) { var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (d) { var n = tabs[(i + d + 3) % 3]; show(n); $("#tab-" + n).focus(); } }); });
  /* set select */
  var sel = $("#c-set"), groups = {};
  SETS.forEach(function (s) { if (!groups[s.theme]) { groups[s.theme] = document.createElement("optgroup"); groups[s.theme].label = s.theme; sel.appendChild(groups[s.theme]); } var o = document.createElement("option"); o.value = s.id; o.textContent = s.id + " " + s.title; groups[s.theme].appendChild(o); });
  Object.keys(groups).forEach(function (t) { var o = document.createElement("option"); o.value = t; o.textContent = t; $("#s-theme").appendChild(o); });
  try { var sv = JSON.parse(localStorage.getItem(KEY) || "null"); if (sv) { sel.value = sv.set || "P01"; $("#c-emo").value = sv.emo || "温暖"; $("#c-lay").value = sv.lay || ""; $("#c-pal").value = sv.pal || ""; $("#v-name").value = sv.name != null ? sv.name : "团子"; $("#v-date").value = sv.date || ""; $("#v-habit").value = sv.habit || ""; } } catch (e) {}
  function cur() { return SETS.filter(function (s) { return s.id === sel.value; })[0] || SETS[0]; }
  function opts() { return { set: cur(), emotion: $("#c-emo").value, layout: $("#c-lay").value || cur().layout, palette: $("#c-pal").value || "", vars: { 名字: $("#v-name").value, 日期: $("#v-date").value, 习惯: $("#v-habit").value }, photo: state.photo && $("#c-rights").checked ? state.photo.url : null }; }
  var last = null;
  function render() {
    var o = opts(); last = PM.cardSVG(o);
    $("#c-prev").innerHTML = last.svg; var sv = $("#c-prev svg"); sv.removeAttribute("width"); sv.removeAttribute("height"); sv.setAttribute("role", "img"); sv.setAttribute("aria-label", "纪念卡预览：" + last.text);
    var m = [];
    if (last.left.length) m.push(["warn", "还有占位符没填：" + last.left.join("、") + "。下载的文件里会保留 {" + last.left.join("}、{") + "}。"]);
    if (!last.fit) m.push(["warn", "文字太长，这个版式放不下，换个版式或缩短名字。"]);
    if (state.photo && !$("#c-rights").checked) m.push(["warn", "照片还没确认使用权，预览和下载都先用构图草图。"]);
    if (state.photo && state.photo.exif) m.push(["note", "已去掉这张照片里的拍摄信息（EXIF）。"]);
    if (!m.length) m.push(["ok", "可以下载。文字 " + last.lines + " 行，字号 " + last.size + " mm。"]);
    li($("#c-msg"), m);
    try { localStorage.setItem(KEY, JSON.stringify({ set: sel.value, emo: $("#c-emo").value, lay: $("#c-lay").value, pal: $("#c-pal").value, name: $("#v-name").value, date: $("#v-date").value, habit: $("#v-habit").value })); } catch (e) {}
  }
  ["#c-set", "#c-emo", "#c-lay", "#c-pal", "#c-rights"].forEach(function (s) { $(s).addEventListener("change", render); });
  ["#v-name", "#v-date", "#v-habit"].forEach(function (s) { $(s).addEventListener("input", render); });
  /* 照片：用 canvas 重新编码，去掉 EXIF */
  function loadPhoto(file, maxPx) {
    return new Promise(function (res, rej) {
      var done = false, timer = setTimeout(function () { if (!done) { done = true; rej(new Error("照片处理超过 8 秒，可能太大了；换一张小一点的，或先用构图草图")); } }, 8000);
      var ok = function (v) { if (!done) { done = true; clearTimeout(timer); res(v); } }, bad = function (e) { if (!done) { done = true; clearTimeout(timer); rej(e); } };
      var fr = new FileReader();
      fr.onerror = function () { bad(new Error("读不了这个文件")); };
      fr.onload = function () {
        var bytes = new Uint8Array(fr.result), exif = PM.hasExif(bytes);
        var url = URL.createObjectURL(new Blob([bytes], { type: file.type })); var im = new Image();
        im.onload = function () { var k = Math.min(1, maxPx / Math.max(im.width, im.height)); var c = document.createElement("canvas"); c.width = Math.round(im.width * k); c.height = Math.round(im.height * k); c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(url); ok({ url: c.toDataURL("image/jpeg", 0.86), w: c.width, h: c.height, exif: exif, name: file.name }); };
        im.onerror = function () { URL.revokeObjectURL(url); bad(new Error("这不是能打开的图片")); };
        im.src = url;
      };
      fr.readAsArrayBuffer(file);
    });
  }
  $("#c-photo").addEventListener("change", function (e) { var f = e.target.files[0]; if (!f) return; loadPhoto(f, 1800).then(function (p) { state.photo = p; render(); }, function (err) { state.photo = null; render(); li($("#c-msg"), [["warn", err.message]]); }); });
  $("#b-nophoto").addEventListener("click", function () { state.photo = null; $("#c-photo").value = ""; render(); });
  function fname(ext) { var o = opts(); return "memorial-" + o.set.id + "-" + o.emotion + "-" + o.layout + "." + ext; }
  $("#b-svg").addEventListener("click", function () { render(); dl(fname("svg"), '<?xml version="1.0" encoding="UTF-8"?>\n' + last.svg, "image/svg+xml"); });
  $("#b-json").addEventListener("click", function () { var o = opts(); dl("set-" + o.set.id + ".json", JSON.stringify({ set: o.set, emotion: o.emotion, layout: o.layout, filledText: last.text, unfilled: last.left, note: "本站原创文字，宠物为虚构；照片不包含在 JSON 里" }, null, 2), "application/json"); });
  $("#b-png").addEventListener("click", function () {
    render(); var o = opts(), L = PM.LAYOUTS[o.layout], W = Math.round(L.w / 25.4 * 300), H = Math.round(L.h / 25.4 * 300);
    var im = new Image(); im.onload = function () { var c = document.createElement("canvas"); c.width = W; c.height = H; c.getContext("2d").drawImage(im, 0, 0, W, H); c.toBlob(function (b) { var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = fname("png"); document.body.appendChild(a); a.click(); setTimeout(function () { a.remove(); }, 500); }, "image/png"); };
    im.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(last.svg);
  });
  /* 相册 */
  var lastA = null;
  function renderAlbum() {
    var t = +$("#a-target").value; $("#a-tv").textContent = t;
    if (!state.album.length) { $("#a-prev").innerHTML = '<p class="empty">还没有照片。选几张，或先用空白框试排。</p>'; $("#b-asvg").disabled = true; li($("#a-msg"), []); return; }
    var ok = $("#a-rights").checked, real = state.album.some(function (x) { return x.src; });
    var items = state.album.map(function (x) { return { ar: x.ar, cap: x.cap, src: x.src && ok ? x.src : null }; });
    lastA = PM.albumSVG(items, { target: t, title: $("#a-title").value });
    $("#a-prev").innerHTML = lastA.svg; var sv = $("#a-prev svg"); sv.removeAttribute("width"); sv.removeAttribute("height"); sv.setAttribute("role", "img"); sv.setAttribute("aria-label", "相册页预览，" + items.length + " 张，" + lastA.rows + " 行");
    var m = [["ok", items.length + " 张排成 " + lastA.rows + " 行" + (lastA.scale < 0.95 ? "；超出一页，已整体缩小到 " + Math.round(lastA.scale * 100) + "%，建议减少张数或调低行高" : "") + "。"]];
    if (real && !ok) m.unshift(["warn", "照片还没确认使用权，先用空白框代替。"]);
    li($("#a-msg"), m); $("#b-asvg").disabled = false;
  }
  $("#a-files").addEventListener("change", function (e) {
    var fs = Array.prototype.slice.call(e.target.files, 0, 24);
    Promise.all(fs.map(function (f) { return loadPhoto(f, 1200).then(function (p) { return { ar: p.w / p.h, src: p.url, cap: "" }; }, function () { return null; }); })).then(function (list) { state.album = list.filter(Boolean); renderAlbum(); });
  });
  $("#b-asample").addEventListener("click", function () { var r = [1.5, 0.75, 1, 1.333, 0.667, 1.5, 1, 1.778, 0.75, 1.333, 1, 1.5]; state.album = r.map(function (a, i) { return { ar: a, cap: SETS[i].title, src: null }; }); renderAlbum(); });
  ["#a-target", "#a-title", "#a-rights"].forEach(function (s) { $(s).addEventListener("input", renderAlbum); $(s).addEventListener("change", renderAlbum); });
  $("#b-asvg").addEventListener("click", function () { if (lastA) dl("album-page.svg", '<?xml version="1.0" encoding="UTF-8"?>\n' + lastA.svg, "image/svg+xml"); });
  /* 源文件列表 */
  function renderList() {
    var th = $("#s-theme").value, q = $("#s-q").value.trim(), body = $("#s-body"), n = 0; body.innerHTML = "";
    SETS.forEach(function (s) {
      if (th && s.theme !== th) return; if (q && (s.title + s.texts.join("") + s.comp).indexOf(q) < 0) return; n++;
      var tr = document.createElement("tr");
      [s.id, s.title, s.theme].concat(s.texts).forEach(function (v) { var td = document.createElement("td"); td.textContent = v; tr.appendChild(td); });
      var td = document.createElement("td"), b = document.createElement("button"); b.type = "button"; b.textContent = "用这套做卡"; b.addEventListener("click", function () { sel.value = s.id; render(); show("a"); $("#tab-a").focus(); }); td.appendChild(b); tr.appendChild(td); body.appendChild(tr);
    });
    $("#s-n").textContent = "共 " + n + " 套";
  }
  $("#s-theme").addEventListener("change", renderList); $("#s-q").addEventListener("input", renderList);
  $("#b-md").addEventListener("click", function () { dl("pet-memorial-30-sets.md", PM.toMarkdown(SETS), "text/markdown;charset=utf-8"); });
  $("#b-alljson").addEventListener("click", function () { dl("pet-memorial-30-sets.json", JSON.stringify(SETS, null, 2), "application/json"); });
  render(); renderList();
})();
