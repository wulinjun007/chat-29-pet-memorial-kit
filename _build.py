# -*- coding: utf-8 -*-
"""生成 index.html（Apple 风 bento 版）。自包含，不依赖仓库外的模块。

用法：python3 _build.py
数据来源：_content.py（页面文字）、_rounds.py（去 AI 味轮次）、report.md 的仓库表（★、许可证、提交）、
trials/*.json（验证结果）、samples/research-2026-12-17.json（同题仓库、全球做法、设计依据）。"""
import sys, pathlib, json, re, html, datetime
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from _content import *  # noqa: F401,F403
import _rounds, _data
R = json.loads((HERE / "samples/research-2026-12-17.json").read_text(encoding="utf-8"))


def E(s):
    return html.escape(str(s), quote=True)


SITE = "https://wulinjun007.github.io/chat-29-pet-memorial-kit/"
PAW = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><ellipse cx="12" cy="15.6" rx="5.4" ry="4.5"/><circle cx="5.4" cy="10.2" r="2.4"/><circle cx="9.7" cy="6.8" r="2.4"/><circle cx="14.3" cy="6.8" r="2.4"/><circle cx="18.6" cy="10.2" r="2.4"/></svg>'
LOCK = '<svg class="i i-s" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><rect x="4" y="9" width="12" height="8" rx="2"/><path d="M7 9V6.5a3 3 0 0 1 6 0V9"/></svg>'
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cellipse cx='12' cy='15.6' rx='5.4' ry='4.5' fill='%23f5f5f7'/%3E%3Ccircle cx='5.4' cy='10.2' r='2.4' fill='%23f5f5f7'/%3E%3Ccircle cx='9.7' cy='6.8' r='2.4' fill='%23f5f5f7'/%3E%3Ccircle cx='14.3' cy='6.8' r='2.4' fill='%23f5f5f7'/%3E%3Ccircle cx='18.6' cy='10.2' r='2.4' fill='%23f5f5f7'/%3E%3C/svg%3E"
KIND = {"ok": "c-ok", "mid": "c-mid", "no": "c-no", "info": "c-info", "mut": "c-mut"}


def chip(kind, text):
    return '<span class="chip %s">%s</span>' % (KIND[kind], E(text))


def tile(span, inner, cls=""):
    return '<div class="tile s%d%s">%s</div>' % (span, (" " + cls) if cls else "", inner)


def sbar(parts):
    """parts: [(kind, 名称, 数量), ...]，宽度按占比。纯装饰，数据写在图例里。"""
    tot = sum(p[2] for p in parts)
    return '<div class="sbar" aria-hidden="true">%s</div>' % "".join('<i class="k-%s" style="width:%.1f%%"></i>' % (k, 100.0 * n / tot) for k, _, n in parts)


def legend(parts):
    return '<ul class="legend">%s</ul>' % "".join("<li>%s<b>%d</b> 项</li>" % (chip(k, name), n) for k, name, n in parts)


def src_link(url, name):
    return '<a class="src" href="%s">来源：%s</a>' % (E(url), E(name))


# ---------- 页头 ----------
def head():
    desc = "对话 29「原创宠物纪念内容资产」：30 套原创纪念文字与构图说明，配一个在浏览器里出纪念卡、排相册页、下载源文件的工具。全部在浏览器里运行，不上传任何东西。"
    og = ""
    if (HERE / "media/og.png").exists():
        og = '<meta property="og:image" content="%smedia/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' % SITE
    return ('<!doctype html>\n<html lang="zh-CN" class="no-js">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>宠物纪念卡工作台 · 对话 29</title>\n<meta name="description" content="%s">\n<meta name="theme-color" content="#0a0a0a">\n<meta name="color-scheme" content="dark">\n'
            '<meta property="og:type" content="website">\n<meta property="og:title" content="宠物纪念卡工作台 · 对话 29">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n%s'
            '<link rel="icon" href="%s">\n<link rel="stylesheet" href="styles.css">\n'
            '<script>document.documentElement.classList.replace("no-js","js");document.addEventListener("DOMContentLoaded",function(){requestAnimationFrame(function(){requestAnimationFrame(function(){document.documentElement.classList.add("ready")})})});</script>\n'
            '</head>\n<body>\n<a class="skip" href="#tool">跳到工具</a>\n' % (E(desc), E(desc), SITE, og, FAVICON))


NAV = [("s01", "需求"), ("s02", "分层"), ("s03", "仓库"), ("s04", "原理"), ("tool", "工作台"), ("s06", "100×"), ("s07", "风险"), ("s08", "模型"), ("s09", "去 AI 味"), ("verify", "验证")]


def nav():
    links = "".join('<a href="#%s">%s</a>' % (i, E(t)) for i, t in NAV)
    return ('<nav class="nav" aria-label="页面导航"><div class="nav-in"><a class="brand" href="#top">%s宠物纪念卡工作台<span class="brand-no">对话 29</span></a>'
            '<div class="nav-links">%s</div></div></nav>\n' % (PAW, links))


def sec_head(no, kicker, title, id_):
    return '<header class="sec-head"><p class="sec-kicker"><span class="sec-num">%s</span>%s</p><h2 id="h-%s">%s</h2></header>\n' % (E(no), E(kicker), id_, E(title))


def section(id_, no, kicker, title, body, aria=True):
    return '<section id="%s" class="sec" aria-labelledby="h-%s">\n%s%s\n</section>\n\n' % (id_, id_, sec_head(no, kicker, title, id_), body)


def blk(title, body, id_=None):
    return '<div class="blk"%s>\n<h3>%s</h3>\n%s\n</div>\n' % ((' id="%s"' % id_) if id_ else "", title, body)


# ---------- 封面 ----------
def hero():
    intro = ('<div class="tile s7 tile-intro" style="--i:0"><p class="eyebrow">对话 29 · 宠物纪念内容资产 · 采集日期 2026-12-17</p>'
             '<h1>宠物纪念卡工作台</h1><p class="sub">把对话 29 里的「30 套宠物纪念内容」重新做了一遍：30 套原创文字和构图说明，加一个能直接出卡、排相册、下载源文件的工具。宠物是虚构的，照片由你自己放。</p>'
             '<div class="cta"><a class="btn btn-primary" href="#tool">开始做一张卡</a><button type="button" class="btn btn-ghost" data-goto="c">看 30 套源文件</button></div>'
             '<p class="hero-meta">%s<span>全部在浏览器里运行，不上传任何东西。</span><a href="#support">正在难过？这里有能倾诉的电话</a></p></div>' % LOCK)
    prev = ('<figure class="tile s5 tile-visual hoverable" style="--i:1"><div class="well well-flat" data-preview="P01" data-emo="温暖" data-name="团子"></div>'
            '<figcaption>竖版明信片 100×148 mm · 默认的构图草图 · 页面打开时现场渲染</figcaption></figure>')
    kpis = "".join('<div class="tile s2 kpi" style="--i:%d"><b>%s</b><span>%s</span></div>' % (i + 2, n, t) for i, (n, t) in enumerate([("30", "套原创内容"), ("90", "段情绪文字"), ("4", "种印刷尺寸"), ("20", "个基础设施仓库")]))
    photo = ('<figure class="tile s4 tile-photo hoverable" style="--i:6"><img src="media/hero-ai.svg" alt="AI 生成图：水彩风格的橘猫睡在窗台上，旁边一盆蕨类，画纸用亚麻胶带贴住" width="1152" height="864">'
             '<figcaption>AI 生成 · 页面配图，不用在卡片里</figcaption></figure>')
    return '<header class="hero wrap" id="top">\n<div class="bento">%s%s%s%s</div>\n</header>\n\n' % (intro, prev, kpis, photo)


# ---------- 01 需求 ----------
def s01():
    qa = "".join('<article class="tile s3 qa"><p class="who">%s 问</p><p class="q">%s</p></article>' % (E(w), E(q)) for w, q in EXPERTS)
    a = blk("专家 4 问", '<div class="bento">%s</div>' % qa)
    steps = "".join("<li><b>%s</b><span>%s</span></li>" % (t, d) for t, d in REWRITE)
    b = blk("重写后的需求", tile(12, '<ol class="steps">%s</ol>' % steps))
    cnt = [["ok", "复算", 0], ["mut", "推断", 0], ["mid", "待核验", 0]]
    disp = lambda s: {"实测通过": "复算"}.get(s, s)
    cards = ""
    for claim, how, st, src in CLAIMS:
        st = disp(st)
        k = {"复算": "ok", "推断": "mut", "待核验": "mid"}[st]
        for c in cnt:
            if c[1] == st:
                c[2] += 1
        src_txt = "trials/t1_result.json" if src.startswith("trials/") else src
        link = '<a href="%s">trials/t1_result.json</a>' % src_txt if src.startswith("trials/") else E(src_txt)
        cards += ('<article class="tile s4 claim"><p class="claim-top">%s</p><h4>%s</h4><p>%s</p><p class="src-p">%s</p></article>'
                  % (chip(k, st), E(claim), E(how), link))
    summ = ('<div class="tile s4"><h4>9 个说法的结论</h4>%s%s<p class="small">%s</p></div>' % (sbar(cnt), legend(cnt), E(CLAIMS_NOTE)))
    c = blk("对话里的数字，逐个复算或核对", '<div class="bento">%s%s</div>' % (summ, cards))
    return a + b + c + global_block()


def entry(d, phone=False):
    tag = '<span class="tag">%s</span>' % E(d["region"]) if d.get("region") else ""
    out = '<li><p class="e-name"><b>%s</b>%s</p><p>%s</p>' % (E(d["name"]), tag, E(d["fact"]))
    if phone and d.get("phone"):
        out += '<p class="phone"><span class="lb">电话</span>%s</p>' % E(d["phone"])
    return out + "<p>%s</p></li>" % src_link(d["url"], d["source"])


def global_block():
    g = R["global"]
    sup = "".join(entry(d, True) for d in g["support"])
    use = "".join('<li><p>%s</p><p>%s</p></li>' % (E(x["text"]), src_link(x["url"], x["src"])) for x in g["wording_use"])
    avo = "".join('<li><p>%s</p><p>%s</p></li>' % (E(x["text"]), src_link(x["url"], x["src"])) for x in g["wording_avoid"])
    t1 = tile(5, "<h4>能找谁说</h4><ul class=\"entries\">%s</ul>" % sup)
    t2 = tile(7, '<h4>话怎么说</h4><div class="two"><div><p class="sub-h ok">可以这样</p><ul class="entries compact">%s</ul></div><div><p class="sub-h no">别这样</p><ul class="entries compact">%s</ul></div></div>' % (use, avo))
    t3 = tile(4, "<h4>去处与纪念日</h4><ul class=\"entries\">%s</ul>" % "".join(entry(d) for d in g["places"]))
    t4 = tile(4, "<h4>行业标准</h4><ul class=\"entries\">%s</ul>" % "".join(entry(d) for d in g["standards"]))
    t5 = tile(4, "<h4>还该知道的</h4><ul class=\"entries\">%s</ul>" % "".join(entry(d) for k in ("culture", "market", "privacy") for d in g[k]))
    n = sum(len(g[k]) for k in ("support", "places", "standards", "culture", "market", "privacy")) + len(g["wording_use"]) + len(g["wording_avoid"])
    lede = '<p class="blk-lede">上面四个问题，别人已经想过、也写过。下面 %d 条逐条打开原页面核对过（%s）；电话和开放时间以对方官网为准。</p>' % (n, g["checked_at"])
    return blk("全球怎么做：宠物告别的支持与做法", lede + '<div class="bento">%s%s%s%s%s</div>' % (t1, t2, t3, t4, t5), "support")


# ---------- 02 分层 ----------
def s02():
    out = ""
    for i, (tier, see, loop, against, goal) in enumerate(TIERS):
        lad = '<div class="ladder" aria-hidden="true">%s</div>' % "".join('<i class="%s"></i>' % ("on" if j == i else "") for j in range(4))
        body = (lad + '<h3>%s</h3><dl><div><dt>怎么看这件事</dt><dd>%s</dd></div><div><dt>评估闭环</dt><dd>%s</dd></div>'
                '<div><dt>对抗检查</dt><dd>%s</dd></div><div><dt>目标函数</dt><dd>%s</dd></div></dl>') % (E(tier), E(see), E(loop), E(against), E(goal))
        out += '<article class="tile s3 tier">%s</article>' % body
    return '<p class="lede">这一节全部是推断，不是任何人的真实做法。</p>\n<div class="bento">%s</div>\n' % out


# ---------- 03 仓库 ----------
def repo_meta():
    md = (HERE / "report.md").read_text(encoding="utf-8")
    out = {}
    for ln in md.splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*([\w.-]+/[\w.-]+)\s*\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*([0-9a-f]{7}) (\d{4}-\d\d-\d\d) \d\d:\d\d\s*\|", ln)
        if m:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            out[m.group(2)] = dict(rank=int(m.group(1)), stars=int(m.group(3)), lic=m.group(4), sha=m.group(5), date=m.group(6), use=cells[12] if len(cells) > 12 else "")
    return out


def justify_svg():
    box = 'fill="#1c1c1e" stroke="rgba(255,255,255,.2)"'
    box_o = 'fill="#1c1c1e" stroke="#ff9f0a"'
    return ('<svg viewBox="0 0 440 250" role="img" aria-label="示意图：左侧是目标行高和上下 25%% 的范围；上面一行三张图，行高在范围内，成行；下面一行两张图，行高超出范围，要把下一张拉进来重排"><title>目标行高 ± 容差决定一行放几张</title>'
            '<rect x="0" y="70" width="72" height="84" rx="8" fill="rgba(41,151,255,.16)"/>'
            '<line x1="0" y1="70" x2="72" y2="70" stroke="#2997ff" stroke-dasharray="4 4"/><line x1="0" y1="154" x2="72" y2="154" stroke="#2997ff" stroke-dasharray="4 4"/>'
            '<text x="36" y="60" text-anchor="middle" class="j-s">+25%%</text><text x="36" y="120" text-anchor="middle" class="j-t">目标行高</text><text x="36" y="174" text-anchor="middle" class="j-s">−25%%</text>'
            '<rect x="92" y="36" width="120" height="56" rx="4" %s/><rect x="218" y="36" width="84" height="56" rx="4" %s/><rect x="308" y="36" width="124" height="56" rx="4" %s/>'
            '<text x="92" y="112" class="j-g">行高 56：在范围内，成行</text>'
            '<rect x="92" y="134" width="190" height="84" rx="4" %s/><rect x="288" y="134" width="144" height="84" rx="4" %s/>'
            '<text x="92" y="240" class="j-o">行高 84：超出范围，把下一张拉进来再算</text></svg>') % (box, box, box, box_o, box_o)


def branches():
    cols = [("ok", "正常", BRANCHES["normal"]), ("mid", "超时", BRANCHES["timeout"]), ("no", "人工退回", BRANCHES["manual"])]
    out = "".join('<div class="fcol k-%s-c"><h4>%s</h4><ol>%s</ol></div>' % (k, E(n), "".join("<li>%s</li>" % E(s) for s in steps)) for k, n, steps in cols)
    return tile(12, '<p class="flow-start">%s</p><div class="flow-cols">%s</div>' % (E(BRANCHES["start"]), out), "flow")


BIG3 = ["2,328 个框，最大差 0", "4 种尺寸，像素全对", "A4 横版 1 页，16 组裁切线"]


def s03():
    meta = repo_meta()
    rows = ""
    for name, fit, col, run, mt, status, mech, use in sorted(REPOS, key=lambda r: meta[r[0]]["rank"]):
        m = meta[name]
        bar = "".join('<i class="b%d" style="width:%d%%"></i>' % (i + 1, v) for i, v in enumerate((fit, col, run, mt)))
        rows += ('<li class="rrow"><span class="rn" aria-hidden="true">%d</span><div class="rmain"><a class="rname" href="https://github.com/%s">%s</a>'
                 '<p class="mech">%s</p><p class="meta">★ %s · %s · %s · <code>%s</code></p></div>'
                 '<div class="rbar"><div class="bar" aria-hidden="true">%s</div><p class="meta">适配 %d · 协同 %d · 追踪 %d · 维护 %d</p></div>'
                 '<span class="score">%d</span>%s</li>') % (
            m["rank"], name, E(name), E(mech) + (" · " + E(use) if use else ""), format(m["stars"], ","), E(m["lic"]), m["date"], m["sha"], bar, fit, col, run, mt, fit + col + run + mt,
            chip("ok" if status == "实测通过" else "mut", status))
    lg = '<div class="rank-foot"><p class="meta">条形按四项得分拼成：适配（满分 40）、协同（30）、追踪恢复（20）、维护许可（10），总长就是总分（满分 100）。</p><p class="meta">%s</p></div>' % E(REPO_FOOT)
    a = '<p class="lede">%s</p>\n' % E(REPO_INTRO)
    b = blk("20 个基础设施仓库，按总分排", tile(12, '<ol class="rank" aria-label="候选仓库排名">%s</ol>%s' % (rows, lg), "rank-tile"))
    top = ""
    for (name, status, text, cmd), big in zip(TOP3, BIG3):
        nm, ver = name.rsplit(" ", 1)
        top += ('<article class="tile s4 top3 hoverable"><p class="claim-top">%s</p><h4>%s <span class="ver">%s</span></h4><p class="big">%s</p><p>%s</p><pre tabindex="0"><code>%s</code></pre></article>'
                % (chip("ok", status), E(nm), E(ver), E(big), E(text), E(cmd)))
    c = blk("Top3 试跑", '<div class="bento">%s</div>' % top)
    d = blk("最值得移植：flickr/justified-layout 的「目标行高 ± 容差」", '<div class="bento">%s%s</div>' % (tile(7, "<p>%s</p>" % E(PORT[1].rstrip("」"))), tile(5, justify_svg(), "diagram")))
    e = blk("工具的三条分支：正常 / 超时 / 人工退回", '<div class="bento">%s</div>' % branches())
    return a + b + c + d + e + peers()


def peers():
    st = R["same_topic"]
    cards = ""
    for d in st:
        lic = d["license"]
        lic = '<span class="lic-none">未声明许可证</span>' if lic == "未声明" else E(lic)
        cards += ('<article class="tile s3 peer hoverable"><p class="claim-top">%s</p><h4><a href="https://github.com/%s">%s</a></h4>'
                  '<p class="meta">★ %d · %s · 最近提交 %s</p><p>%s</p><p class="take"><b>对本站的启发</b>%s</p></article>') % (
            chip("mut", "只读说明，未试跑"), d["repo"], E(d["repo"]), d["stars"], lic, d["pushed"], E(d["what"]), E(d["take"]))
    nolic = sum(1 for d in st if d["license"] == "未声明")
    lede = ('<p class="blk-lede">%s 同题仓库很少、也很小：星数最高的是 %d。下面 %d 个是挨个读 README 挑出来的；其中 %d 个没有声明许可证，默认保留所有权利，只能看思路，不能拷代码。</p>'
            % (E(R["same_topic_method"]), max(d["stars"] for d in st), len(st), nolic))
    return blk("同题仓库：GitHub 上做宠物纪念的项目", lede + '<div class="bento">%s</div>' % cards)


# ---------- 04 原理 ----------
def s04():
    fp = "".join('<li><h3>%s</h3><p>%s</p></li>' % (E(q), E(a)) for q, a in FP)
    unit = ('<div class="tile s5"><p class="big">一张卡 = 一段文字 + 一个画面 + 一个尺寸</p><div class="unit-fig">'
            '<div class="u"><span class="u-k">文字</span><span class="u-v">温暖 / 怀旧 / 欣慰，任选一种语气</span></div><span class="u-op" aria-hidden="true">+</span>'
            '<div class="u"><span class="u-k">画面</span><span class="u-v">构图草图，或你自己有权使用的照片</span></div><span class="u-op" aria-hidden="true">+</span>'
            '<div class="u"><span class="u-k">尺寸</span><span class="u-v">4 种印刷尺寸</span></div></div>'
            '<p class="small">模板只能给结构。照片，和那只宠物具体的小习惯，只有你自己有，所以占位符里专门留了 {习惯}。</p>'
            '<p class="u-h">能改的只有 3 个占位符</p><ul class="ph"><li><code>{名字}</code><span>最多 12 字</span></li><li><code>{日期}</code><span>最多 12 字</span></li><li><code>{习惯}</code><span>最多 14 字</span></li></ul></div>')
    a = '<div class="bento">%s%s</div>\n' % (tile(7, '<ol class="fp">%s</ol>' % fp), unit)
    acts = "".join("<li>%s</li>" % E(x) for x in ACTIONS)
    b = blk("结论行动", tile(12, '<ol class="steps num">%s</ol>' % acts))
    return a + b


# ---------- 05 工具 ----------
def sizes_svg():
    boxes = [("相册对页", "297×210 mm", "3508×2480 px", 4, 4, 386, 273), ("竖版明信片", "100×148 mm", "1181×1748 px", 400, 4, 130, 192),
             ("方形卡", "120×120 mm", "1417×1417 px", 544, 4, 156, 156), ("横版卡", "148×100 mm", "1748×1181 px", 400, 212, 192, 124)]
    out = ""
    for name, mm, px, x, y, w, h in boxes:
        cx, cy = x + w / 2.0, y + h / 2.0
        out += ('<rect x="%d" y="%d" width="%d" height="%d" rx="5" fill="#1c1c1e" stroke="rgba(255,255,255,.2)"/>'
                '<text x="%.0f" y="%.0f" text-anchor="middle" class="d-t">%s</text><text x="%.0f" y="%.0f" text-anchor="middle" class="d-s">%s</text><text x="%.0f" y="%.0f" text-anchor="middle" class="d-s">%s</text>'
                % (x, y, w, h, cx, cy - 12, E(name), cx, cy + 6, mm, cx, cy + 22, px))
    return ('<svg viewBox="0 0 704 340" role="img" aria-label="四种印刷尺寸按真实比例画在一起：相册对页 297×210 毫米，竖版明信片 100×148，方形卡 120×120，横版卡 148×100"><title>四种印刷尺寸，按真实比例</title>%s</svg>' % out)


def tool():
    lede = ('<p class="lede">三个工具：<b>纪念卡</b>选一套、换名字、换情绪和版式，下载可编辑的 SVG 或 300 dpi 的 PNG；<b>相册页</b>把几张照片排成整齐的 A4 横版一页；'
            '<b>30 套源文件</b>可以筛选、整套下载。全部在浏览器里运行，不上传任何东西。</p>\n')
    tb = (HERE / "_tool.html").read_text(encoding="utf-8").strip() + "\n"
    after = ('<div class="blk">\n<h3>输出长什么样</h3>\n<div class="bento">%s%s</div>\n</div>\n' % (
        tile(7, sizes_svg(), "diagram"),
        '<figure class="tile s5 tile-photo hoverable"><img src="media/still-ai.svg" alt="AI 生成图：木地板上放着红色项圈、旧网球、牵绳和一小束干花" width="1152" height="864" loading="lazy"><figcaption>AI 生成 · 示意「最爱的玩具」「第一只项圈」这类构图，不是成品插画</figcaption></figure>'))
    return lede + tb + after


# ---------- 06 100× ----------
LEVER = {"内容套数": ("mut", "不值得"), "使用人数": ("ok", "值得"), "版式数量": ("mut", "不值得"), "打印": ("ok", "值得试"), "相册张数": ("ok", "值得"),
         "语言": ("mid", "暂不做"), "个性化": ("mid", "暂不做"), "提醒": ("no", "不做"), "合作方": ("info", "先找 1 家验证"), "插画": ("info", "约稿并签授权后再做")}


def s06():
    out = ""
    for lever, now, x100, verdict in X100:
        k, label = LEVER[lever]
        head_x, detail = x100.split("：", 1)
        tail = verdict[len(label):].lstrip("。， ") if verdict.startswith(label) else verdict
        out += ('<article class="tile s4 lev"><div class="claim-top"><h3>%s</h3>%s</div><p class="jump"><b>%s</b><span class="jump-to"><span aria-hidden="true">→ ×100</span><b>%s</b></span></p>'
                '<p>%s</p>%s</article>') % (E(lever), chip(k, label), E(now), E(head_x), E(detail), ("<p class=\"verdict\">%s</p>" % E(tail)) if tail else "")
    return '<p class="lede">只分析，不改代码。</p>\n<div class="bento">%s</div>\n' % out


# ---------- 07 风险 ----------
def s07():
    g = {"高": [], "中": [], "低": []}
    for i, (risk, lv, fix) in enumerate(RISKS, 1):
        g[lv].append((i, risk, fix))
    parts = [("no", "高", len(g["高"])), ("mid", "中", len(g["中"])), ("mut", "低", len(g["低"]))]
    li = lambda items: "".join('<li><span class="rn" aria-hidden="true">%d</span><div><p class="risk">%s</p><p class="fix">%s</p></div></li>' % (i, E(r), E(f)) for i, r, f in items)
    summ = tile(12, "<h3>20 个风险，按等级分</h3>%s%s" % (sbar(parts), legend(parts)))
    a = tile(5, '<h3 class="k-no-t">高 · %d 项</h3><ul class="risks">%s</ul>' % (len(g["高"]), li(g["高"])), "risk-g k-no-b")
    b = tile(7, '<h3 class="k-mid-t">中 · %d 项</h3><ul class="risks">%s</ul>' % (len(g["中"]), li(g["中"])), "risk-g k-mid-b")
    c = tile(12, '<h3 class="k-mut-t">低 · %d 项</h3><ul class="risks three">%s</ul>' % (len(g["低"]), li(g["低"])), "risk-g k-mut-b")
    return '<div class="bento">%s<div class="s5 stack">%s%s</div>%s</div>\n' % (summ, a, c, b)


# ---------- 08 模型 ----------
def s08():
    out = ""
    for i, (name, how) in enumerate(MODELS, 1):
        out += '<article class="tile s3 model"><span class="rn" aria-hidden="true">%d</span><p class="tname">%s</p><p>%s</p></article>' % (i, E(name), E(how))
    ex = "".join('<article class="tile s6 model extra"><p class="tname">%s</p><p>%s</p></article>' % (E(n), E(h)) for n, h in EXTRA)
    return blk("20 个模型", '<div class="bento">%s</div>' % out) + blk("额外两个", '<div class="bento">%s</div>' % ex)


# ---------- 09 去 AI 味 + 设计依据 ----------
def s09():
    out = ""
    for title, rounds in _rounds.ROUND_GROUPS:
        li = ""
        for r, t, prob, found, fix, verify in rounds:
            li += ('<li><p class="r-head"><span class="rn">%s</span><time>%s</time></p><h4>%s</h4><dl><div><dt>怎么发现</dt><dd>%s</dd></div>'
                   '<div><dt>怎么改</dt><dd>%s</dd></div><div><dt>怎么验证</dt><dd>%s</dd></div></dl></li>' % (E(r), E(t), E(prob), E(found), E(fix), E(verify)))
        out += '<div class="round-g"><h3 class="rg">%s</h3><ol class="rounds">%s</ol></div>' % (E(title), li)
    a = tile(12, out)
    note = '<p class="small">完整记录在 <a href="iterations/ROUND_LOG.md">iterations/ROUND_LOG.md</a>。</p>'
    d = R["design"]
    rows = "".join('<tr><td><a href="%s">%s</a></td><td>%s</td><td>%s</td></tr>' % (E(x["url"]), E(x["name"]), E(x["what"]), E(x["taken"])) for x in d["read"])
    top = "".join("<li><span class=\"rn\">%d</span><a href=\"https://github.com/%s\">%s</a><span class=\"meta\">%s★ · %s</span></li>" % (i, r, r, format(s, ","), E(w)) for i, (r, s, w) in enumerate(d["top50"], 1))
    table = ('<div class="tw" tabindex="0" role="region" aria-label="设计依据"><table><thead><tr><th>读了什么</th><th>取哪一部分</th><th>具体数值</th></tr></thead><tbody>%s</tbody></table></div>'
             '<details class="top50"><summary>GitHub 星数前 50 的设计系统与组件库（2026-12-17 查）</summary><p class="small">%s</p><ol class="ds">%s</ol></details>') % (rows, E(d["top50_method"]), top)
    b = blk("这次改版参考了什么", tile(12, table))
    return a + note + b


# ---------- 10 验证 ----------
def load(p):
    f = HERE / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def verify():
    t1, tj, tr, t5, t5l = load("trials/t1_result.json"), load("trials/t3_justify.json"), load("trials/t3_render_print.json"), load("trials/t5_result.json"), load("trials/t5_live_result.json")
    V = []
    if t1: V.append(("t1 核心单元测试", "node", "%d/%d 通过" % (t1["passed"], t1["total"]), "trials/t1_result.json"))
    if tj: V.append(("t3 相册排版", "对照 justified-layout 4.1.0", "%d 组 %s 个框，最大差 %s" % (tj["cases"], format(tj["boxes"], ","), tj["maxAbsDiff"]), "trials/t3_justify.json"))
    if tr: V.append(("t3 渲染与拼版", "resvg-js 300 dpi + pdf-lib A4", "4 种尺寸像素全部符合；PDF %d 页 %s×%s pt" % (tr["pdf"]["pages"], tr["pdf"]["widthPt"], tr["pdf"]["heightPt"]), "trials/t3_render_print.json"))
    if t5: V.append(("t5 页面与工具", "本地，Chromium", "%d/%d 通过" % (t5["passed"], t5["total"]), "trials/t5_result.json"))
    if t5l: V.append(("t5 页面与工具", "线上地址", "%d/%d 通过" % (t5l["passed"], t5l["total"]), "trials/t5_live_result.json"))
    hc = HERE / "trials/head_check.txt"
    if hc.exists(): V.append(("curl -sI 线上全部文件", "逐个请求", hc.read_text(encoding="utf-8").strip().splitlines()[-1], "trials/head_check.txt"))
    tiles = "".join('<article class="tile s4 vchk"><p class="claim-top">%s<span class="meta">%s</span></p><h3>%s</h3><p class="big">%s</p><p class="src-p"><a href="%s">%s</a></p></article>'
                    % (chip("ok", "通过"), E(sub), E(name), E(res), rec, rec) for name, sub, res, rec in V)
    asks = "".join("<li>%s</li>" % E(a) for a in ASKS)
    return '<div class="bento">%s</div>\n' % tiles + blk("需要你确认或操作", tile(12, '<ul class="plain">%s</ul>' % asks))


def footer():
    return ('<footer class="wrap foot">本站文字与代码由 w2930 为对话 29 制作，MIT 许可。30 套纪念内容为本站原创，宠物为虚构；对话里的说法凡未核对的都标了「%s」。两张配图为 AI 生成。</footer>\n'
            '<script src="lib/core.js"></script>\n<script src="data/sets.js"></script>\n<script src="app.js"></script>\n<script src="ui.js"></script>\n</body>\n</html>\n' % E(SRC))


def main():
    sets = _data.build()
    body = (section("s01", "01", "专家 4 问 · ①–⑤", "先问清楚，再重写需求", s01())
            + section("s02", "02", "年薪分层 AI 思维", "四个层级各自会怎么做（推断）", s02())
            + section("s03", "03", "≤20 个真实仓库 · 同题仓库 · Top3 试跑", "20 个真实仓库，Top3 试跑", s03())
            + section("s04", "04", "第一性原理 7 问", "拆到底，剩下什么", s04())
            + section("tool", "05", "建站 · 交互工具", "纪念卡工作台", tool())
            + section("s06", "06", "100× 分析", "哪些放大值得，哪些不值得", s06())
            + section("s07", "07", "对照 HMI 主线", "20 个风险", s07())
            + section("s08", "08", "20 个心智模型 + 额外", "用哪些模型来想这件事", s08())
            + section("s09", "09", "去 AI 味 · 首版五轮 + 改版五轮", "每轮修一个真实问题", s09())
            + section("verify", "10", "验证 · 只放在这里", "验证结果", verify()))
    html_out = head() + nav() + hero() + '<main class="wrap">\n' + body + '</main>\n' + footer()
    (HERE / "index.html").write_text(html_out, encoding="utf-8")
    print("ok", len(REPOS), "repos;", len(_rounds.ROUNDS), "+", len(_rounds.ROUNDS_V2), "rounds;", len(sets), "sets;", html_out.count("<section "), "sections")


if __name__ == "__main__":
    main()
