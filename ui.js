/* 页面层脚本，和工具逻辑（app.js）分开：封面示例卡、分段控件的滑块、导航高亮、封面按钮跳转。 */
(function () {
  "use strict";
  var PM = window.PM, SETS = window.PM_SETS;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)").matches : false;

  /* 1. 封面示例卡：用工具的同一段渲染代码（lib/core.js）现场画，不是截图 */
  if (PM && SETS) {
    $$("[data-preview]").forEach(function (el) {
      var set = SETS.filter(function (s) { return s.id === el.getAttribute("data-preview"); })[0];
      if (!set) return;
      var emo = el.getAttribute("data-emo") || "温暖";
      var r = PM.cardSVG({ set: set, emotion: emo, layout: el.getAttribute("data-layout") || set.layout, palette: el.getAttribute("data-pal") || "", vars: { 名字: el.getAttribute("data-name") || "团子", 日期: el.getAttribute("data-date") || "", 习惯: el.getAttribute("data-habit") || "" } });
      el.innerHTML = r.svg;
      var sv = $("svg", el);
      if (sv) { sv.removeAttribute("width"); sv.removeAttribute("height"); sv.setAttribute("role", "img"); sv.setAttribute("aria-label", "纪念卡示例：" + set.id + " " + set.title + "，" + emo + "版。" + r.text); }
    });
  }

  /* 2. 分段控件：滑块跟着选中的标签走；切换 aria-selected 是 app.js 的事，所以等它处理完再量 */
  var seg = $(".seg");
  function moveSeg() {
    if (!seg) return;
    var on = $('[role="tab"][aria-selected="true"]', seg);
    if (!on) return;
    seg.style.setProperty("--x", on.offsetLeft + "px");
    seg.style.setProperty("--w", on.offsetWidth + "px");
  }
  if (seg) {
    seg.addEventListener("click", function () { requestAnimationFrame(moveSeg); });
    seg.addEventListener("keydown", function () { setTimeout(moveSeg, 0); });
    window.addEventListener("resize", moveSeg);
    moveSeg();
  }

  /* 3. 导航高亮：滚动到哪一节，对应链接标成当前位置 */
  var links = $$(".nav-links a"), nav = $(".nav");
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); }).filter(Boolean);
  var last = "";
  function spy() {
    var y = window.scrollY + (nav ? nav.offsetHeight : 0) + window.innerHeight * 0.35, cur = secs[0];
    secs.forEach(function (s) { if (s.offsetTop <= y) cur = s; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) cur = secs[secs.length - 1];
    if (cur && cur.id !== last) {
      last = cur.id;
      links.forEach(function (a) { if (a.getAttribute("href") === "#" + last) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    }
  }
  var ticking = false;
  if (secs.length) {
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; spy(); }); } }, { passive: true });
    spy();
  }

  /* 4. 封面上的「看 30 套源文件」：切到那一页、滚到工作台、把焦点交给标签 */
  $$("[data-goto]").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = $("#tab-" + b.getAttribute("data-goto")), tool = document.getElementById("tool");
      if (!t || !tool) return;
      t.click();
      tool.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
      t.focus({ preventScroll: true });
    });
  });
})();
