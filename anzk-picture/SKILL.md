---
name: anzk-picture
description: 科研插图、论文统计图（含 Nature 系 16k+ 交互参考图库）、LaTeX 实验表格、纯矢量 SVG/draw.io 架构图、AI 位图与 Blender 3D 渲染全栈技能（融合 PaperBanana、PaperDraw、AgentFigureGallery、scibox-diagram、Blender 5.2/5.3 与 imagegen）。支持 Nature 顶刊参考图检索与人类审美记忆闭环、PaperBanana 五智能体方法图/统计图生成与评审、PaperDraw 整篇论文多模型并行竞稿/TeX 点数级印刷排版/LaTeX 色带表格与 PDF 字体碰撞质检（figcheck）、HTML5+SVG / draw.io 纯矢量图、Blender 三维渲染与 QA、AI 位图与色键抠图合成。
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, Python 3.11+
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# anzk-picture：科研架构图、论文图表/表格、AI 位图与 Blender 3D 渲染全栈技能

本技能由 `PaperBanana` + `PaperDraw` + `AgentFigureGallery` + `scibox-diagram` + `blender-core` + `blender-rendering` + `blender-asset-qa` + `imagegen` 八大模块融合而成，所有可执行脚本、子引擎、字体与参考文档均独立封装在本目录（`paperbanana/`、`paperdraw/`、`agentfiguregallery/`、`scripts/`、`references/`、`assets/`）内（`AgentFigureGallery` 的 16,341 张完整顶刊参考图像包通过环境变量 `AGENT_FIGURE_GALLERY_ROOT` 外部挂载），不依赖其他技能。

## 一、路径选择
| 需求场景 | 推荐路径 | 核心入口 |
|---|---|---|
| 写科研统计图/多面板实验图代码前：从 **16,341 张 Nature 系顶刊库**检索参考、网页交互挑图并导出源码与审美记忆包 | **路径 F：AgentFigureGallery 顶刊选图与审美记忆流** | `references/agent-figure-gallery-guide.md` + `agentfiguregallery` CLI（`query`→`gallery --serve`→`prefer`→`bundle`） |
| 从单段论文 Method 或原始数据快速规划生成顶会方法架构图、统计图 | **路径 A：PaperBanana 五步规划评审流** | `paperbanana/skill/run.py` 或按 `references/paperbanana-neurips-guide.md` + `neurips2025_{diagram,plot}_style_guide.md` 执行 |
| 整篇 LaTeX 论文图表统筹（Figure 1/实验图/LaTeX 色带实验表/附录）、TeX pt 精确栏宽活字排版、多模型并行竞稿与 PDF 印刷质检 | **路径 E：PaperDraw 论文图表与印刷质检引擎** | `references/paperdraw-guide.md` + `paperdraw/scripts/{figkit,printpage,figcheck,round,artist}.py` |
| 2D 可编辑矢量架构图、技术路线图、全景闭环机制图（`.drawio` / 纯矢量 `HTML+SVG→PDF`） | **路径 B：draw.io / HTML+SVG 科研矢量图** | `scripts/{roadmap_5band,framework_3col,stageflow_3col,taskflow_land,render_svg_pdf}.py` + `references/{dl-vector-ha2f,visual-style-gallery}.md` |
| 3D 立体卡片、玻璃/金属质感模块、光影透视架构图或三维资产 | **路径 C：Blender 3D 建模与渲染** | `scripts/run_in_blender.py` + `render_batch.py` + `qa_check.py` |
| 角色徽章、概念插画、图标贴图、局部重绘、绿幕/纯色透明抠图 | **路径 D：AI 位图生成与抠图** | 内置 `image-generator` 或 `scripts/image_gen.py` + `remove_chroma_key.py` |
| 顶刊统计图黄金组合：Nature 16k 库挑图 + TeX 精确栏宽绘制 + PDF 印刷质检 | **路径 F + E 协同** | `agentfiguregallery` 选定参考源码 → `figkit.py` 按栏宽绘制 → `figcheck.py` 验字体嵌入与零碰撞 |

---

## 二、路径 A：PaperBanana 论文插图与统计图引擎（原 `PaperBanana`）

完整五智能体提示词规范见 `references/paperbanana-neurips-guide.md`；原版完整 NeurIPS 2025 方法图与统计图审美指南见 `references/neurips2025_diagram_style_guide.md` 与 `references/neurips2025_plot_style_guide.md`。

1. **内置 PaperBanana CLI 直接运行（`paperbanana/skill/run.py`）**：
   - 环境与密钥：需安装 `paperbanana/requirements.txt`（推荐 `uv pip install -r paperbanana/requirements.txt`），配置环境变量 `OPENROUTER_API_KEY`（推荐，单 Key 通吃推理与生图）或 `GOOGLE_API_KEY`（或在 `paperbanana/configs/model_config.yaml` 中填写）。
   - 执行命令：
     ```bash
     python paperbanana/skill/run.py \
       --content-file method.txt \
       --caption "Figure 1: Overview of the proposed architecture" \
       --task diagram \
       --aspect-ratio 21:9 \
       --max-critic-rounds 3 \
       --num-candidates 10 \
       --retrieval-setting auto \
       --exp-mode demo_full \
       --output architecture.png
     ```
   - 完整参数：`--content` / `--content-file`（二选一必填）、`--caption`（必填）、`--task`（默认 `diagram`）、`--output`（默认 `output.png`，多候选自动输出 `<stem>_0.png`…）、`--aspect-ratio`（`21:9`/`16:9`/`3:2`）、`--max-critic-rounds`（默认 `3`）、`--num-candidates`（默认 `10`，单候选耗时约 3–10 分钟，10 候选并行约 10–30 分钟）、`--retrieval-setting`（`auto`/`manual`/`random`/`none`，建议保持 `auto`，首次自动通过 `huggingface_hub` + `pyarrow` 下载 `PaperBananaBench` 到 `paperbanana/data/`）、`--main-model-name`（默认 `gemini-3.1-pro-preview`）、`--image-gen-model-name`（默认 `gemini-3.1-flash-image-preview`，可选 `gemini-3-pro-image-preview`）、`--exp-mode`（`demo_full` 含 Stylist / `demo_planner_critic` 不含 Stylist）。

2. **Agent 本地免外部依赖五步流（当未配外部 API 或需落成矢量/Matplotlib 代码时）**：
   - **Retriever → Planner**：提炼参考图结构，可选先定视觉隐喻（`pipeline`/`map`/`layered stack`/`control loop`/`branching tree`/`hub-and-spoke`），输出含模块连接、算子、背景色、线宽与图标的极详尽描述（**画面内严禁画入 `Figure X:` 图题**）。
   - **Stylist**：严格对照 `references/neurips2025_diagram_style_guide.md`（10%–15% 低饱和分区浅色 `#F5F5DC`/`#E6F3FF`/`#E0F2F1`/`#F3E5F5`、暖色可训练/冷色冻结、5–10px 圆角过程框 vs 尖角数据/3D 张量堆叠/圆柱存储、直角折线网络 vs 贝塞尔系统逻辑、实线前向 vs 虚线梯度跳连、无衬线标签 vs 斜体衬线数学变量、🔥/❄️ 语义图标核验、Agent/CV/理论三类学科风格）或 `references/neurips2025_plot_style_guide.md`（纯白/浅灰底、禁 `Jet/Rainbow` 改用 `Viridis/Magma/Coolwarm`、纹理+点形无障碍区分、黑色平头误差棒、稀疏折线必带几何点标+阴影置信带、粗白边环形图、正方形内标数热力图、`alpha~0.2` 雷达图、Lollipop 点图）做审美精修，保语义不篡改、优稿不盲改。
   - **Visualizer → Critic（最多 3 轮）**：调用内置 `image-generator`、`draw.io` 或 Matplotlib 渲染后，逐项自审忠实度、拼写乱码、示例公式/数值准确性、遮挡重叠与冗余文字配色图例，在原描述上做增量修正直至达标。

---

## 三、路径 B：draw.io 科研矢量示意图（原 `scibox-diagram`）
1. **内置模板**（`python scripts/<模板脚本>.py content.json -o out.drawio`）：
   - `roadmap_5band`（954×1296 竖版五带：问题→数据指标→方法机制→结果→推广，`references/roadmap-5band.md`）
   - `framework_3col`（1026 宽三栏：左阶段链/中内容块/右方法清单，`references/framework-3col.md`）
   - `stageflow_3col`（1000 宽三栏：阶段推进/决策分支/输出，`references/stageflow-3col.md`）
   - `taskflow_land`（1360 宽 16:9 横版多任务流水线，`references/taskflow-land.md`）
2. **手写 XML 与复刻铁律**（详见 `references/{authoring,icons,replication,self-check,preflight-rules,adding-templates}.md`）：
   - 先定栅格与列基线，同族盒子同宽同步距；中文手动断行（16px 字号 160px 宽每行 ≤9 字），竖排逐字 `<br>` 堆叠（禁 `horizontal=0`）；连线端点离盒边 `1px`，一分多/多合一用“竖线+横母线+分支”。
   - 校验、预览与导出：`python scripts/check_layout.py fig.drawio --strict` → `python scripts/export_figure.py fig.drawio` / `python scripts/preview_html.py fig.drawio`。
3. **顶刊深度学习纯矢量 `HTML5+SVG` 分块精绘流**：复杂神经网络/强化学习机制图按 `references/dl-vector-ha2f.md`（十色体系、2.5D 叠层张量块/特征条/算子胶囊、先单画第一块确认画风再零交叉拼接），或按 `references/visual-style-gallery.md` 中的沉淀范式（如 **Style 01 莫兰迪五色阶 S 型闭环全景图**：框外数字圆徽章 + 浅粉彩母框 + 纯白圆角子卡 + 内嵌微公式与拇指函数/网络微图 + 底部虚线迭代总线），并用 `python scripts/render_svg_pdf.py diagram.html --pdf fig1.pdf --png fig1.png` 导出 `rasters == 0` 的 100% 纯矢量 PDF 与 450 DPI PNG。

---

## 四、路径 C：Blender 5.2/5.3 建模、渲染与强制 QA（原 `blender-*`）
1. **无头执行入口**（自动输出 `@@JSON@@`，首次可跑 `scripts/env_report.py`）：
   ```bash
   python scripts/run_in_blender.py --blend in.blend <script.py> -- --save out.blend
   python scripts/run_in_blender.py --expr "import bpy; print(len(bpy.data.objects))"
   ```
2. **5.2/5.3 编码铁律**（详见 `references/{api-changes-5x,bpy-patterns}.md`）：
   - 优先用 Data API（`bpy.data`/`bmesh`/`mesh.attributes`/`foreach_get`），少用 `bpy.ops`（必用时加 `with bpy.context.temp_override(...):` 并验 `{'FINISHED'}`）；着色节点按 `n.type == "BSDF_PRINCIPLED"` 查找而非 `name`。
   - **5.x 迁移**：`scene.node_tree` → `scene.compositing_node_group`（5.3 `compositor_effects`）；弃用 `material.use_nodes`；`BLENDER_EEVEE_NEXT` → `BLENDER_EEVEE`；布尔 `FAST` → `FLOAT`；修改器输入用 `mod.properties.inputs.Socket_2.value`。
   - 1 单位 = 1 米，明确命名对象，倒角/导出/渲染前必执行 `transform_apply` 应用旋转与缩放。
3. **渲染管线**：
   ```bash
   python scripts/run_in_blender.py --blend scene.blend scripts/render_batch.py -- --engine CYCLES --preset final --res 1920 1080 --out //render/hero_#### --frames 1
   ```
   - 预设：`preview`（64 spp/0.05/50%）、`final`（512 spp/0.01）、`product`（1024 spp/透明底），自动优选 GPU（OptiX > CUDA > HIP > Metal > oneAPI）。
   - 引擎与光线：`CYCLES` 成图开 `adaptive_threshold` 0.01–0.05 + OIDN `RGB_ALBEDO_NORMAL`，大面柔光 Area Light，`diffuse_bounces >= 4`，`indirect_clamp = 5.0~10.0`；`BLENDER_EEVEE` 预览开 `use_raytracing`（需 GPU 上下文）；`BLENDER_WORKBENCH` 白模检查。
   - 色彩：写实用 `AgX`（`Punchy`/`Base Contrast`）；精确还原科研图表色值用 **`Khronos PBR Neutral`** 或 `Standard`；透明底设 `film_transparent = True` 导出 RGBA PNG。
4. **交付前强制 QA 门禁**：
   - 几何与材质审计：`python scripts/run_in_blender.py --blend scene.blend scripts/qa_check.py -- --profile render`（排查 `zfighting`、`back_to_back`、`floating`、`inside_out_islands`、`nonmanifold_edges`、`duplicate_verts`、`unapplied scale` 与贴图色彩空间），修至 `"pass": true`。
   - 多角度目视抽检：`python scripts/run_in_blender.py --blend scene.blend scripts/review_shots.py -- --mode random`，确认无穿模、遮挡与文字模糊后再交付。

---

## 五、路径 D：AI 位图生成与色键抠图（原 `imagegen`）
1. **生成与编辑**：优先调用环境内置 `image-generator`；批量、透明底或精细控制 OpenAI Images API（默认 `gpt-image-1.5`，需 `OPENAI_API_KEY`，详见 `references/{cli,image-api,prompting,sample-prompts,codex-network}.md`）时用 CLI：
   ```bash
   python scripts/image_gen.py generate --prompt "..." --size 1024x1024 --quality high --background transparent --output-format png --out out.png
   python scripts/image_gen.py edit --image src.png --mask mask.png --prompt "..." --out edited.png
   ```
2. **边缘去溢色抠图**：若有绿幕/纯色残留，运行 `python scripts/remove_chroma_key.py --input raw.png --output cutout.png` 输出干净透明 PNG，再与 draw.io / Blender 底图合成。

---

## 六、路径 E：PaperDraw 整篇论文图表/LaTeX 表格与印刷质检引擎（原 `PaperDraw`）

完整工具用法、四类展示体裁（Figure 1 / 实验图 / Banded 色带实验表 / 附录）规范与多模型竞稿协议见 `references/paperdraw-guide.md`（原版详细编排文档位于 `paperdraw/ORGANIZER.md`、`paperdraw/kinds/*/guide.md` 与 `paperdraw/references/{plots,tables}.md`）。

1. **三大即插即用印刷级工具（单张图也可直接调用）**：
   - **字体自动嵌入矢量打印**：`python paperdraw/scripts/printpage.py PAGE.html [OUT.pdf]`（自动注入 `paperdraw/fonts/` 下的 `Lexend` 与 `Roboto Serif` 开源精良字体，用 `@page { size: Wpt Hpt; margin: 0 }` 按论文精确栏宽点数导出真矢量活字 PDF + 3× PNG；亦支持 `SCRIPT.py` 与 `picture.tex`）。
   - **TeX 点数级 Matplotlib 套件（`paperdraw/scripts/figkit.py`）**：按 `\the\columnwidth` / `\the\textwidth`（pt）精确布局，外置偏移坐标轴（`OFFSET=5pt`）、内置 `pdf.fonttype=42` 零 Type 3 字体与精确字形宽度测量 `K.text_width()`。
   - **PDF 印刷硬指标质检门禁（`paperdraw/scripts/figcheck.py`）**：任何论文 PDF 插图交付前运行 `python paperdraw/scripts/figcheck.py FIGURE.pdf --width <栏宽pt> --floor 7.0`，强制核验：尺寸误差 `<=0.75pt`、字体 100% 嵌入且零 Type 3、字号 `>=7pt`、线宽 `>=0.4pt`、零文字重叠/裁切/穿线。
2. **LaTeX 实验表与整篇规划核心准则**：
   - 正文表格采用 **Banded 设计感样式**（着色表头 + `\aboverulesep=0pt` 无缝交替浅色行带 + 零竖线 + 单列可选内嵌 `\rule{W}{H}` 微条形图），附录表格采用纯 `booktabs` **Open 样式**；超宽改结构禁强缩。
   - 全篇先定 `display-plan.md`（一图一结论、图表不重复同一数据或单一形式、全篇共用语义色板与 `Lexend`/`Roboto Serif` 字体、禁用平庸 Arial/Helvetica、禁中圆点 `·` 分隔符与斜排长标签）。
3. **多模型并行竞稿流水线**：本机已在 `paperdraw/interface/installed.py` 接通 `codex` 与 `claude` 双家族并完成 Windows 原生适配；建立 `studio.json` 后可通过 `round.py draw STUDIO 4` 并行出 4 版盲选方案，再用 `artist.py say` 精修、`round.py proof` 做双模型 + 幽灵数字（`strays`）三重校对。（注：涉及编译 `.tex` 表格与 `onpage.py` 整页预览的功能需本机安装 `tectonic` 或 TeX Live `latexmk`。）

---

## 七、路径 F：AgentFigureGallery 顶刊（Nature 系 16,341 图）交互选图与审美记忆流

完整流程、Nature 色板（`NPG` / `Paul Tol`）与图库扩展门禁见 `references/agent-figure-gallery-guide.md`；轻量 CLI、Web 看板前端与 10 类图型示范代码内置于 `agentfiguregallery/`，完整 16,341 张图像知识库通过环境变量 `AGENT_FIGURE_GALLERY_ROOT` 指向外部克隆目录（新机器可通过 `agentfiguregallery setup --pack full-public` 一键拉取）。

1. **先选图再写代码闭环**：
   - 查候选规模：`agentfiguregallery query --task "<绘图需求>"`
   - 开本地选图看板（`http://127.0.0.1:8765/`）：`agentfiguregallery gallery --plot-type <10大类型之一> --task "<需求>" --limit 50 --serve`
   - 记录偏好并导出源码包：`agentfiguregallery prefer --session <session_id> --like <ID> --select <ID>` → `agentfiguregallery bundle --session <session_id> --copy-scripts`
   - 读取 `outputs/reference_sessions/<session_id>/export_bundle/reference_bundle.json` 中的稳定 ID（如 `BENCH-...`/`HEAT-...`/`EMB-...`）与原始复现脚本实现绘图代码（严禁将数 GB 图库载入上下文，也严禁复用被 `reject`/`global_reject` 的风格）。
2. **内置 Nature 10 类图型代码基线**：`agentfiguregallery/examples/plot_type_examples/render_plot_type_examples.py` 提供 `bar_chart`、`benchmark_performance`、`box_violin_distribution`、`embedding_plot`、`heatmap_matrix`、`line_chart`、`microscopy_panel`、`multi_panel_figure`、`scatter_plot`、`spatial_map` 的开箱 Matplotlib 模板（NPG 八色板 `#3C5488/#00A087/#E64B35/...`、去顶右轴、`pdf.fonttype=42`、小写粗体 `a/b/c` 子图角标）。

---

## 八、参考图风格持续学习与图鉴沉淀（`references/visual-style-gallery.md`）
当用户发来新的参考样图要求学习充实本技能时，按**「1. 裁剪画布与像素级实测 HEX 色板 → 2. 拆解宏观拓扑动线与比例 → 3. 提炼容器嵌套层级与连接符语义 → 4. 归纳微观图元/公式混排语法」**四步提取：将裁剪后的干净样图归档至 `assets/style-gallery/styleXX-<name>.png`，在 `references/visual-style-gallery.md` 中去重追加或合并为新风格条目（同步更新顶部索引表），必要时在 `SKILL.md` 补一行路由索引，保持主文件精炼不膨胀。
