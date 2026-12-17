# -*- coding: utf-8 -*-
import sys, pathlib, json
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "_w2930"))
import build as B
from build import E, wrap, img_svg
from _content import *
from _rounds import ROUNDS, VERIFY_EXTRA
import _data
SETS = _data.build()
PAPER, INK, MUT, RULE, LEAF, PINK, TAPE, BG = "#f3efe3", "#3b2e24", "#5e5246", "#d3c9b2", "#55663a", "#9a4f59", "#e3d7bb", "#ece7da"
SERIF = "Noto Serif CJK SC, Source Han Serif SC, Songti SC, serif"
SANS = "Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif"
def tape(x, y, w, h, rot):
    return '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" fill-opacity=".85" transform="rotate(%d %d %d)"/>' % (x, y, w, h, TAPE, rot, x + w // 2, y + h // 2)
def repo_svg(r):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 300" width="560" height="300" role="img" aria-label="%s">' % E("%s 卡片：总分 %d，%s" % (r["name"], r["score"], r["status"])), '<title>%s</title>' % E(r["name"]),
         '<rect width="560" height="300" fill="%s"/>' % BG, '<rect x="14" y="14" width="532" height="272" fill="%s" stroke="%s"/>' % (PAPER, RULE), tape(4, 12, 70, 20, -32), tape(488, 260, 70, 20, -32)]
    o.append('<text x="40" y="62" font-family="%s" font-size="22" font-weight="700" fill="%s">%s</text>' % (SERIF, INK, E(r["name"])))
    for i, ln in enumerate(wrap(r["mech"], 26)[:2]): o.append('<text x="40" y="%d" font-family="%s" font-size="15" fill="%s">%s</text>' % (92 + i * 22, SANS, INK, E(ln)))
    for i, ln in enumerate(wrap(r["desc"], 44)[:2]): o.append('<text x="40" y="%d" font-family="%s" font-size="12" fill="%s">%s</text>' % (148 + i * 17, SANS, MUT, E(ln)))
    segs = [("适配", r["fit"], 40), ("协同", r["col"], 30), ("追踪", r["run"], 20), ("维护", r["mt"], 10)]
    for i, (k, v, mx) in enumerate(segs):
        y = 196 + i * 18
        o.append('<text x="40" y="%d" font-family="%s" font-size="12" fill="%s">%s</text>' % (y + 10, SANS, MUT, k))
        o.append('<rect x="76" y="%d" width="160" height="8" fill="none" stroke="%s"/><rect x="76" y="%d" width="%.1f" height="8" fill="%s"/>' % (y + 2, RULE, y + 2, 160 * v / mx, LEAF))
        o.append('<text x="244" y="%d" font-family="%s" font-size="12" fill="%s">%d/%d</text>' % (y + 10, SANS, INK, v, mx))
    # 采集标签
    o.append('<rect x="330" y="176" width="196" height="94" fill="#fbf8f0" stroke="%s" stroke-width="1"/><rect x="334" y="180" width="188" height="86" fill="none" stroke="%s" stroke-width=".6"/>' % (INK, INK))
    o.append('<text x="344" y="200" font-family="%s" font-size="11" fill="%s">采集号 No. %02d　　%s</text>' % (SANS, MUT, r["rank"], E(r["status"])))
    o.append('<line x1="344" y1="207" x2="512" y2="207" stroke="%s" stroke-width=".5"/>' % RULE)
    o.append('<text x="344" y="246" font-family="%s" font-size="40" font-weight="700" fill="%s">%d</text><text x="396" y="246" font-family="%s" font-size="12" fill="%s">总分 / 100</text>' % (SERIF, PINK, r["score"], SANS, MUT))
    o.append('<text x="344" y="262" font-family="%s" font-size="10.5" fill="%s">★ %s · %s · %s</text>' % (SANS, MUT, r["stars"], E(r["sha"]), E(r["date"][:10])))
    o.append('<text x="40" y="276" font-family="%s" font-size="10.5" fill="%s">%s</text>' % (SANS, MUT, E(r["lic"][:30])))
    o.append("</svg>"); return "".join(o)
def branch_svg(Bd):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 430" width="900" height="430" role="img" aria-label="%s"><title>三分支图</title>' % E(BRANCH_ALT), '<rect width="900" height="430" fill="%s"/>' % BG, '<rect x="12" y="12" width="876" height="406" fill="%s" stroke="%s"/>' % (PAPER, RULE), tape(2, 10, 90, 22, -30), tape(808, 398, 90, 22, -30)]
    o.append('<rect x="270" y="40" width="360" height="44" fill="#fbf8f0" stroke="%s" stroke-width="1.5"/><text x="450" y="68" text-anchor="middle" font-family="%s" font-size="16" font-weight="700" fill="%s">%s</text>' % (INK, SANS, INK, E(Bd["start"])))
    cols = [("正常", Bd["normal"], LEAF, 40), ("超时", Bd["timeout"], "#8a6a2a", 330), ("人工退回", Bd["manual"], PINK, 620)]
    for name, steps, col, x in cols:
        o.append('<path d="M450 84 C450 110 %d 104 %d 128" fill="none" stroke="%s" stroke-width="1.5"/>' % (x + 120, x + 120, col))
        o.append('<rect x="%d" y="128" width="240" height="34" fill="%s"/><text x="%d" y="150" text-anchor="middle" font-family="%s" font-size="15" font-weight="700" fill="#fff">%s</text>' % (x, col, x + 120, SANS, name))
        for i, s in enumerate(steps):
            y = 178 + i * 56
            o.append('<rect x="%d" y="%d" width="240" height="42" fill="#fbf8f0" stroke="%s"/>' % (x, y, col))
            for j, ln in enumerate(wrap(s, 17)[:2]): o.append('<text x="%d" y="%d" text-anchor="middle" font-family="%s" font-size="13" fill="%s">%s</text>' % (x + 120, y + (25 if len(wrap(s, 17)) == 1 else 18 + j * 16), SANS, INK, E(ln)))
            if i < len(steps) - 1: o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s"/>' % (x + 120, y + 42, x + 120, y + 56, col))
    o.append("</svg>"); return "".join(o)
def sec(id_, no, kicker, title, body):
    return '<section id="%s" class="sheet" aria-labelledby="h-%s"><div class="sh-head"><div class="label"><span class="lk">采集号</span><b>%s</b><span class="lk2">%s</span></div><h2 id="h-%s">%s</h2></div><div class="sh-body">%s</div></section>' % (id_, id_, no, E(kicker), id_, E(title), body)
def cover(C):
    return ('<header class="cover"><div class="cv-l"><div class="label big"><span class="lk">对话 29 · 宠物纪念内容资产</span><b>№ 29</b><span class="lk2">采集日期 2026-12-17</span></div>'
            '<h1>宠物纪念卡工作台</h1><p class="sub">把对话 29 里的「30 套宠物纪念内容」重新做了一遍：30 套原创文字和构图说明，加一个能直接出卡、排相册、下载源文件的工具。宠物是虚构的，照片由你自己放。</p>'
            '<div class="kpis"><div><b>30</b><span>套原创内容</span></div><div><b>90</b><span>段情绪文字</span></div><div><b>4</b><span>种印刷尺寸</span></div><div><b>20</b><span>个候选仓库</span></div></div></div>'
            '<figure class="cv-r"><img src="media/hero-ai.svg" alt="AI 生成图：水彩风格的橘猫睡在窗台上，旁边一盆蕨类，画纸用亚麻胶带贴住" width="1152" height="864"><figcaption class="cap">AI 生成 · 页面配图，不用在卡片里</figcaption></figure></header>')
C = dict(repo=REPO, htitle="宠物纪念卡工作台 · 对话 29", desc="对话 29「原创宠物纪念内容资产」：30 套原创纪念文字与构图说明，配一个在浏览器里出纪念卡、排相册页、下载源文件的工具。", style=STYLE, style_desc=STYLE_DESC,
 sec=sec, cover=cover, toolname=TOOLNAME,
 need=dict(experts=EXPERTS, rewrite=REWRITE, claims_note=CLAIMS_NOTE, claims=[(a, b, {"实测通过": "复算"}.get(s, s), d) for a, b, s, d in CLAIMS]),
 tiers=TIERS, repo_intro=REPO_INTRO, repo_foot=REPO_FOOT, top3=TOP3, port=PORT, branches=BRANCHES, branch_alt=BRANCH_ALT, fp=FP, actions=ACTIONS,
 tool_intro=TOOL_INTRO, tool_html=(HERE / "_tool.html").read_text(encoding="utf-8"),
 tool_after='<figure class="wide still"><img src="media/still-ai.svg" alt="AI 生成图：木地板上放着红色项圈、旧网球、牵绳和一小束干花" width="1152" height="864" loading="lazy"><figcaption class="cap">AI 生成 · 示意「最爱的玩具」「第一只项圈」这类构图，不是成品插画</figcaption></figure>',
 x100=X100, risks=RISKS, models=MODELS, extra=EXTRA, rounds=ROUNDS, asks=ASKS,
 repo_svg=repo_svg, branch_svg=branch_svg, extra_scripts='<script src="data/sets.js"></script>',
 footer='本站文字与代码由 w2930 为对话 29 制作，MIT 许可。30 套纪念内容为本站原创，宠物为虚构；对话里的说法凡未核对的都标了「%s」。两张配图为 AI 生成。' % SRC,
 readme_extra="30 套源文件：data/sets.json；核心代码：lib/core.js；相册排版移植自 flickr/justified-layout（MIT）。",
 license="MIT License\n\nCopyright (c) 2026 wulinjun007\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the \"Software\"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n")
def load(p):
    f = HERE / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
t1, tj, tr, t5, t5l = load("trials/t1_result.json"), load("trials/t3_justify.json"), load("trials/t3_render_print.json"), load("trials/t5_result.json"), load("trials/t5_live_result.json")
V = []
if t1: V.append(("t1 核心单元测试（node）", "%d/%d 通过" % (t1["passed"], t1["total"]), "trials/t1_result.json"))
if tj: V.append(("t3 相册排版 vs justified-layout 4.1.0", "%d 组 %d 个框，最大差 %s" % (tj["cases"], tj["boxes"], tj["maxAbsDiff"]), "trials/t3_justify.json"))
if tr: V.append(("t3 resvg-js 300 dpi 渲染 + pdf-lib A4 拼版", "4 种尺寸像素全部符合；PDF %d 页 %s×%s pt" % (tr["pdf"]["pages"], tr["pdf"]["widthPt"], tr["pdf"]["heightPt"]), "trials/t3_render_print.json"))
if t5: V.append(("t5 页面与工具（本地，Chromium）", "%d/%d 通过" % (t5["passed"], t5["total"]), "trials/t5_result.json"))
if t5l: V.append(("t5 页面与工具（线上地址）", "%d/%d 通过" % (t5l["passed"], t5l["total"]), "trials/t5_live_result.json"))
hc = HERE / "trials/head_check.txt"
if hc.exists(): V.append(("curl -sI 线上全部文件", hc.read_text(encoding="utf-8").strip().splitlines()[-1], "trials/head_check.txt"))
V += VERIFY_EXTRA
C["verify"] = V
C["build_md"] = "- 交互工具「%s」：纪念卡（选套、换名字 / 日期 / 习惯、换情绪和版式、可换已授权照片，下载 SVG / 300 dpi PNG / JSON）、相册页（justified 排版，A4 横版 SVG）、30 套源文件（筛选、下载 Markdown / JSON）。\n- 视觉风格：%s（%s）。\n- 图片：media/hero-ai.svg、media/still-ai.svg 为 GenerateImage 生成（AI 生成，已在页面标注），原图压缩后内嵌进 SVG。\n- 发布：main 与 gh-pages 同步，Pages 只从 gh-pages 提供，有 .nojekyll，不用 Actions。" % (TOOLNAME, STYLE, STYLE_DESC)
rows = B.ranked(REPOS, LIC_FIX)
for k, alt in [("hero", "AI 生成图：水彩风格的橘猫睡在窗台上"), ("still", "AI 生成图：红色项圈、旧网球、牵绳和干花")]:
    img_svg(HERE / ("media/%s-ai.jpg" % k), HERE / ("media/%s-ai.svg" % k), alt)
B.write_all(C, HERE, rows)
print("ok", len(rows), "repos;", len(SETS), "sets; V", len(V))
