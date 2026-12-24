# AgentFigureGallery 顶刊（Nature 系 16k+）交互选图与审美记忆规范

整合自 `Dsadd4/AgentFigureGallery`（MIT License）。轻量控制器、Web 选图服务、资源清单与 10 类 Nature 绘图代码模板已内置于 `agentfiguregallery/`；海量视觉图库（`full-public` 共 **16,341 张** *Nature* 及子刊论文复现图与高质量科研绘图候选）作为外部知识库存放并通过环境变量 `AGENT_FIGURE_GALLERY_ROOT`（或 `DRAWING_KB_ROOT`）寻址，严禁把数 GB 预览包直接塞进技能上下文或 Git 仓库。

---

## 一、核心设计原则与 10 大覆盖图型

- **先看图定审美，再写绘图代码**：在编写正式论文统计图/多面板实验图代码前，先向图库发起检索并打开本地浏览器看板（或命令行会话）让用户直观挑选心仪的配色、版式与标注风格，导出含源码路径的 `reference_bundle.json`，拒绝无参照盲写。
- **10 大科研统计与生物/系统图型（`full-public` 16,341 候选）**：
  `bar_chart`（柱状图）、`benchmark_performance`（基准性能对比）、`box_violin_distribution`（箱线/小提琴分布图）、`embedding_plot`（UMAP/t-SNE 降维流形图）、`heatmap_matrix`（热力矩阵）、`line_chart`（折线趋势图）、`microscopy_panel`（显微/图像面板）、`multi_panel_figure`（多子图复合大图）、`scatter_plot`（散点相关性图）、`spatial_map`（空间分布图）。

---

## 二、标准六步人机协同选图工作流

1. **确认知识库根目录与就绪状态**：
   - CLI 自动读取环境变量 `AGENT_FIGURE_GALLERY_ROOT`；未配置或首次在新机器克隆 `anzk-skills` 时，可安装内置包并一键拉取 16k 完整图库：
     ```bash
     pip install -e anzk-picture/agentfiguregallery
     export AGENT_FIGURE_GALLERY_ROOT="$HOME/AgentFigureGallery-KB"
     # Hugging Face 主源（若受限则改用 --manifest anzk-picture/agentfiguregallery/manifests/resource_manifest.github-api.json）
     agentfiguregallery setup --pack full-public --manifest-url https://huggingface.co/datasets/dsadd4/AgentFigureGallery/resolve/main/resource_manifest.json
     agentfiguregallery doctor
     ```
2. **检索匹配图型与候选规模**：
   ```bash
   agentfiguregallery query --task "Nature-style benchmark performance comparison across RL methods"
   ```
3. **生成可视化候选会话并启动本地看板（`http://127.0.0.1:8765/`）**：
   ```bash
   agentfiguregallery gallery --plot-type benchmark_performance --task "Nature-style RL benchmark" --limit 50 --strategy explore --serve
   ```
   *(仅重开已有会话看板可运行 `agentfiguregallery serve --host 127.0.0.1 --port 8765`。)*
4. **记录人类审美偏好（网页点击或 CLI 标记）**：
   ```bash
   agentfiguregallery prefer --session <session_id> --like <ID1> <ID2> --reject <ID3> --select <ID1>
   ```
   - **局部偏好（绑定 `plot_type`）**：`like`（适合当前图型/任务）、`reject`（不适合当前图型，但不会误杀该图在 `multi_panel_figure` 等其他图型中的展示）、`select`（锁定为本次代码实现的直接参考）。
   - **全局跨任务品味记忆**：`global_like`（跨任务长期偏爱）、`global_reject`（在后续所有新会话中永久隐藏）。
   - **ID 规范**：笔记、汇报与提交记录中必须保留稳定的 `stable_candidate_id`（如 `BAR-...`、`BENCH-...`、`HEAT-...`、`EMB-...`），不用 `B01`/`H03` 等临时会话槽位号。
5. **导出参考图与复现脚本包（Bundle）**：
   ```bash
   agentfiguregallery bundle --session <session_id> --copy-scripts
   ```
   读取生成的 `outputs/reference_sessions/<session_id>/export_bundle/reference_bundle.json`（内含选中候选的预览图、`source_repo`、原始复现 Notebook/脚本路径 `script_path_rel`、`what_to_borrow` 与配色版式要点）。
6. **参照源码落地并衔接印刷质检**：
   - 仔细阅读选中候选的源码与模板（不单凭截图硬猜），结合下方内置 *Nature* 代码基线绘制用户真实数据；若需嵌入 LaTeX 论文，最后再用 `paperdraw/scripts/figcheck.py` 做栏宽点数、嵌入字体与文字碰撞终检。

---

## 三、内置 Nature 风格 Matplotlib 基线参数与色板（提炼自 `render_plot_type_examples.py`）

无需联网查库也可直接复用的 *Nature* 系列期刊标准色板与 `rcParams`（完整 10 类图型示范代码见 `agentfiguregallery/examples/plot_type_examples/render_plot_type_examples.py`）：

- **基础墨色与网格**：正文与轴线墨黑 `INK = "#1F2329"`、次要灰 `MID = "#7B8794"`、细网格 `GRID = "#D9DEE6"`、极浅底填充 `LIGHT = "#E8ECF1"`。
- **NPG（Nature Publishing Group）八色板**：
  `["#3C5488", "#00A087", "#E64B35", "#F39B7F", "#8491B4", "#91D1C2", "#7E6148", "#B09C85"]`
- **Paul Tol 色盲友好八色板**：
  `["#332288", "#88CCEE", "#44AA99", "#117733", "#DDCC77", "#CC6677", "#AA4499", "#999933"]`
- **标准排版参数**：`axes.spines.top = False`、`axes.spines.right = False`、`axes.linewidth = 0.95`、`pdf.fonttype = 42`、`svg.fonttype = "none"`；多面板子图左上角编号采用无括号小写粗体字母（`a`, `b`, `c`，`15pt bold`，`x=-0.12, y=1.04`）；显著性横梁采用细折线帽（`lw=0.95`, `clip_on=False`）配居中星号/P 值。

---

## 四、图库自扩展规范（`agentfiguregallery/ExtendAgent/README.md`）

当用户要求扩充某一图型或补充 *Cell* / *Science* / *PNAS* / *eLife* 新参考源时：
1. **必有可见预览图**：只有脚本没有渲染出可见 PNG 的条目不得入库。
2. **保护人类记忆与许可证**：严禁覆盖 `data/reference_global_preferences.json` 与历史会话 `preferences.json`；每条候选必须保留 `stable_candidate_id`、源仓库与开源许可证元数据。
3. **隐私路径硬过滤**：运行 `agentfiguregallery/scripts/check_private_paths.py`，严禁收录含本地私有路径、未公开实验代号或无脚本纯列表（Awesome list / 作业仓库）的条目。
