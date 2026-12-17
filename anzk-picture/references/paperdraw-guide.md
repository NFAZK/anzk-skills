# PaperDraw 整篇论文图表/LaTeX 表格协同与印刷质检规范

整合自 `xzx34/PaperDraw`（完整代码、字体与模板已内置于 `paperdraw/`）。PaperDraw 与 PaperBanana 定位互补：**PaperBanana** 侧重单张方法图/统计图的快速构思与 AI 生图迭代；**PaperDraw** 侧重**整篇 LaTeX 论文全局统筹**（Figure 1、实验图、带色带与单元格微条形图的 LaTeX 实验表、附录图表），所有文字均为 **100% 嵌入字体的真矢量活字（Live Text）**，按论文精确栏宽（`\the\columnwidth` / `\the\textwidth`，单位 TeX pt）排版，并通过 `figcheck.py` 与孤立数字核查（`strays`）执行印刷级硬核质检。

---

## 一、核心工具链（单图/单表可随时独立调用，无需跑完整多 Agent 编排）

1. **印刷级矢量打印（`paperdraw/scripts/printpage.py`）**：
   - **HTML/SVG 页面 → 嵌入字体矢量 PDF + 3× 高清 PNG**：页面用 `@page { size: Wpt Hpt; margin: 0 }` 锁死论文栏宽点数，脚本自动把 `paperdraw/fonts/`（内置 SIL OFL 开源字体 `Lexend` 与 `Roboto Serif`）注入 CSS `@font-face` 并调用无头 Chrome 打印：
     ```bash
     python paperdraw/scripts/printpage.py picture.html picture.pdf
     ```
   - **Matplotlib 脚本 → PDF + 3× PNG**：`python paperdraw/scripts/printpage.py plot_script.py`
   - **LaTeX 表格 → 独立裁剪 PDF + 3× PNG**（需环境安装 `tectonic` 或 `latexmk`）：`python paperdraw/scripts/printpage.py picture.tex`
2. **TeX 点数级 Matplotlib 绘图套件（`paperdraw/scripts/figkit.py`）**：
   - 以论文栏宽（pt）建立左上角原点坐标系，默认关闭 `top/right` 轴线并将左/底轴外移 `5pt`（`OFFSET=5.0`，避免极值点压轴线），内置 `pdf.fonttype = 42` 杜绝 Type 3 字体，详见 `paperdraw/references/plots.md`：
     ```python
     import sys; sys.path.insert(0, "paperdraw/scripts")
     import figkit as K
     K.use(width=234.88, kinds={"a": ("o", K.BLUE, "Ours"), "b": ("s", K.ORANGE, "Baseline")})
     c = K.Canvas(height=150)
     ax = c.axes(44, 28, 175, 92)
     K.points(ax, xs, ys, "a", named=True); K.beside(ax, (x0, y0), "Ours")
     K.frame(ax, xticks, yticks, yfmt="%.2f"); ax.set_ylabel(K.axis_label("Brier score", better="low"))
     K.xlabel(ax, "Training examples", xticks)
     c.save("picture.pdf")
     ```
3. **PDF 印刷级客观质检门禁（`paperdraw/scripts/figcheck.py`）**：
   - 对任意生成的 PDF（无论来自 Matplotlib、Chrome HTML+SVG 还是 draw.io）做自动化体检：
     ```bash
     python paperdraw/scripts/figcheck.py FIGURE.pdf --width 234.88 --floor 7.0
     ```
   - 硬指标校验：**页面宽度**与插槽误差 `<= 0.75pt` 且单页不溢出；**全部字体已嵌入**且无拒稿高危 `Type 3` 字形；**最小字号 `>= 7.0pt`**；**碰撞检测**（文字叠文字、文字被页边裁切、线段穿过文字核心区、文字压散点标记）；**最细线宽 `>= 0.4pt`**（防止打印发虚消失）。

---

## 二、整篇论文四类图表审美与规划铁律（提炼自 `kinds/*/guide.md` & `roles/planner.md`）

1. **全局规划先行（`figures/display-plan.md`）**：
   - 先为整篇论文制定统一的 `display-plan.md`：**一图一结论**，同一结果绝不在图和表中重复展示，整篇论文不连续重复同一种图表形式。
   - **全篇统一色板与字体**：由选定的 Figure 1 定调全篇语义色（同一模型/方法/类别在所有图表与表格中固定同一 HEX 色号；至少包含两组对比色阶 + 5 级以上明度连续渐变；深饱和色承载主数据、浅色仅作底纹）；全篇所有图共用同一套精良字体（推荐内置 `Lexend`、`Roboto Serif`、`Optima` 或 `Times New Roman`，**禁用平庸的 Helvetica / Arial / TeX Gyre Heros**）。
   - **栏宽与版面分布**：Figure 1 置于**第 2 页顶部**；仅当分组极多确需宽度时才跨双栏（`figure*`），常规单组对比一律放单栏且严格压低高度；避免连续多页无图或单页挤满浮动体。
2. **四类展示体裁规范**：
   - **Figure 1（总览图，`kinds/first-figure/guide.md`）**：只读正文不读附录；版面紧凑饱满无边角大块留白，丰富度来自图形结构与层次而非放大卡通图标或堆砌长文；参考 `paperdraw/kinds/first-figure/pool/trustgen-f1.png` 水准，图标小而克制。
   - **实验图（`kinds/experiment/guide.md`）**：主对比结论最醒目；不只画均值/总计，要把背后的个体样本、多次运行分布、分组与排序层次一并画出；子面板共享对齐轴与图例，拒绝拼凑零散小图。
   - **正文实验表（`kinds/table/guide.md` & `references/tables.md`）**：采用 **Banded 设计感表格**——着色表头（`\rowcolor` + 上下支柱 `\rule{0pt}{1.12em}` / `\rule[-0.42em]{0pt}{0pt}`）+ 分组内交替浅色行带（表内设 `\setlength{\aboverulesep}{0pt}\setlength{\belowrulesep}{0pt}` 且不加 `@{}` 防止色带悬空或留白缝），**零竖线**，顶底粗横线、内部细横线；同列小数位严格对齐、单位放表头，最优加粗、次优下划线；可在单列内嵌与数值成比例的微条形图（`\textcolor{name}{\rule{W}{H}}` + 浅色余量段）；超宽时调整表结构而非整体 `\resizebox` 强缩。
   - **附录图表（`kinds/appendix/guide.md`）**：朴素直接、准确整洁，表格采用无底色纯 `booktabs` 的 **Open 风格**，删去不支撑正文任何论断的边角过程记录。
3. **绝对禁令（AI 痕迹清零）**：
   - 禁以中圆点（`·`）分隔词句；禁子图字母后跟一整句长标题；禁超大字号标题/编号；禁软件默认蓝与典型 AI 生成浅底色；禁无意义的密集线条、竖排/斜排长标签（列多时直接转置图表让名称横排）；所有文字与数字必须是矢量活字，绝不把文字烤进位图插画里。

---

## 三、多模型并行竞稿与双盲校对编排（`paperdraw/ORGANIZER.md`）

当用户拥有完整的 LaTeX 论文目录并希望启用 PaperDraw 多 Agent 竞稿流水线时（本机 `paperdraw/interface/installed.py` 已配好 `codex` 与 `claude` 双家族接口）：
1. **建立工作室（Studio）**：在论文 `figures/<name>/studio.json` 中写入 `kind`（`first-figure`/`experiment`/`table`）、实测栏宽 `width`（pt）、建议 `height`、`manuscript` 路径、`slot`、`label` 与 `records` 数据文件。
2. **多模型并行出首稿**：运行 `python paperdraw/scripts/round.py draw STUDIO 4`，4 个独立 Artist 会话（自动均分给 Codex 与 Claude，并分别参考 `pool/` 中不同样图或 `display-plan.md` 中的两种候选图表形态）并行绘图并拼成 `sheet.png` 供作者盲选（主会话只展示不诱导推荐）。
3. **定向精修与重配色**：按作者反馈调用 `artist.py say STUDIO N --words words.md`，或多路并行深化 `round.py draw STUDIO 3 --from N`（分别侧重色彩层次、结构视觉层、数据细节密度；重配色加 `--colours`）。
4. **三重独立校对（`round.py proof STUDIO N`）**：自动并行跑 2 个独立模型校对员（3 倍放大逐箭头逐公式核对原文）+ 1 个确定性脚本（`figcheck.py` + `strays()` 揪出任何既不在正文也不在原始数据中的幽灵数字），由原 Artist 最小改动修正，生成 `before-after.png`。
5. **在页预览与入稿（`onpage.py`）**：编译进论文临时副本预览整页版面（需本地安装 `tectonic` 或 `latexmk`），确认无误后写入正式稿并在 `figures/handover.md` 记录正文中需同步更新的旧描述句。
