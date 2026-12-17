# 进度（29-pet-memorial-kit）

- [x] 2026-12-17 16:44 重读 BRIEF.md 与对话原文；查 STYLES_CLAIMED.md 与 30 个副业站样式，无撞款后登记风格
- [x] 16:51 核验候选仓库元数据（cursor-github，串行 ≥1.1s），未识别许可证的读根目录 LICENSE；安装试跑依赖
- [x] 16:56 GenerateImage 生成 2 张图（间隔 ≥22s），原图存 media/*-ai.orig.jpg，压缩版 *-ai.jpg（不推送 jpg，内嵌进 SVG）
- [x] 17:07 写完 30 套原创内容、lib/core.js、工具、生成器和样式；t1 20/20，t3 排版 0 差、渲染与拼版通过
- [x] 17:10 五轮去 AI 味完成（R1–R5 记入 _rounds.py / iterations/ROUND_LOG.md）；t5 本地通过
- [x] 17:25 建仓 chat-29-pet-memorial-kit（id 1500437660）
- [x] 17:26 推送 main dee96fe（54 个文件，一次 pushFiles）
- [x] 17:26 建 gh-pages 分支（来自 main），Pages 从 gh-pages 提供
- [x] 17:29 线上 curl HEAD 55/55=200、线上 t5 通过，重新生成 #verify 并回推 main + gh-pages
- [x] 2026-12-17 23:50 调研：打开 appleslides.com 截图并读它的 CSS；从 Tailwind / Material 3 / Fluent / Primer / shadcn / Radix 的源文件取动效、圆角和暗色阶数值；GitHub 搜索合并出前 50 设计系统清单
- [x] 2026-12-17 23:50 调研：24 组关键词搜同题仓库并逐个读 README（最高 12★，6 个未声明许可证）；浏览器打开 12 个原始页面核对全球做法（热线、用词、纪念日、标准、市场、Exif）
- [x] 2026-12-18 00:03 重写构建器 _build.py（自包含）、_tool.html、styles.css、ui.js；生成新 index.html（10 节不变，保留全部工具 id 与 app.js 契约）
- [x] 2026-12-18 00:10 改版五轮 R6–R10（首屏留白、文案重复、示意图字号、竖排模型名、窄屏裁切与风险栏失衡）
- [x] 2026-12-18 00:40 t1 20/20；t3 排版 0 差、渲染拼版通过；t5 本地 32/32；axe 0 违规；320–1920 十档无横向溢出；关动效 / 关 JS 正常
- [x] 2026-12-18 00:40 删除旧生成器 _gen_site.py 与旧示意图 media/branches.svg、media/repos/；t5 脚本改跨平台找浏览器，补 make_exif_sample.py
