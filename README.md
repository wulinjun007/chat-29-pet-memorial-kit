# 宠物纪念卡工作台 · 对话 29

对话 29「原创宠物纪念内容资产」：30 套原创纪念文字与构图说明，配一个在浏览器里出纪念卡、排相册页、下载源文件的工具。另有两个新补充的板块：GitHub 上的同题仓库（宠物纪念方向）和全球怎么做（宠物离世的哀伤支持、用词指引、纪念日与后事标准），以及这次 Apple 风改版的设计依据。

- 线上：https://wulinjun007.github.io/chat-29-pet-memorial-kit/
- 报告：report.md
- 去 AI 味记录：iterations/ROUND_LOG.md
- 试跑与测试：trials/
- 研究来源：samples/research-2026-12-17.json（同题仓库、全球做法、前 50 设计系统与动效 token）

## 文件

- `index.html` 页面（由 `_build.py` 生成，不要手改）
- `styles.css` 样式：Apple 风 bento，纯黑底，动效 token 写在 `:root`
- `app.js` 工具的交互逻辑（纪念卡 / 相册页 / 源文件），`ui.js` 页面层脚本（封面示例卡、分段滑块、导航高亮）
- `lib/core.js` 核心：填词、折行、排版、SVG 输出、justified 相册排版（浏览器与 node 共用）
- `data/sets.json`、`data/sets.js` 30 套源文件；`_sets.py`、`_data.py` 是它的 Python 来源
- `_content.py` 页面文字；`_rounds.py` 两轮五轮记录；`_tool.html` 工作台模板；`_build.py` 构建脚本（`python3 _build.py`）
- `media/hero-ai.svg`、`media/still-ai.svg` 两张 AI 生成配图（已标注）

## 测试

```bash
cd trials && npm i
node t1_core.js && node t3_justify.js && node t3_render_print.js
python3 make_exif_sample.py            # t5 用的带 GPS 的测试照片
node t5_page.mjs http://127.0.0.1:47129/ t5_result.json   # 浏览器用 PM_CHROME 或 Playwright 缓存自动找
```
