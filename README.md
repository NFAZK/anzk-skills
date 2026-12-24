# anzk-skills

一套面向科研写作、学术答辩 PPT、顶会科研绘图与学术海报制作的 AI Agent 技能集（兼容 **Antigravity**、**Codex CLI**、**Claude Code**、**Cursor** 等支持 `SKILL.md` 规范的智能体环境）。

仓库内包含 4 个彼此独立、职责清晰的技能模块，覆盖从**论文与报告文字打磨 → 科研架构图/统计图/3D 渲染 → 答辩与路演 PPT 精修 → 国际会议学术海报生成**的完整科研交付链路。

---

## 模块总览

| 技能名称 | 核心用途 | 关键能力与内置工具 |
|---|---|---|
| **[`anzk-writing`](./anzk-writing/SKILL.md)** | 全场景写作、润色与去 AI 味规范 | 中英文 AI 腔黑名单拦截、15–30 字短句拆分、Perplexity & Burstiness 节奏控制、反防御性“发布会叙事”、`IEEEtran` 双栏排版避坑、中英专项微调指令与保字数小改工作流 |
| **[`anzk-picture`](./anzk-picture/SKILL.md)** | 科研架构图、论文统计图（Nature 16k+ 交互图库）、LaTeX 实验表、3D 渲染与 AI 配图全栈技能 | 集成 **6 条绘图与质检管线**：<br>1. **AgentFigureGallery 引擎**：**16,341 张** *Nature* 及子刊复现图交互选图看板（`http://127.0.0.1:8765/`）、人类审美记忆闭环（`like`/`reject`/`select` → `reference_bundle.json`）与 10 大科研图型 Nature 代码基线<br>2. **PaperBanana 引擎**：五智能体（Retriever→Planner→Stylist→Visualizer→Critic）方法图/统计图规划与 NeurIPS 2025 审美指南<br>3. **PaperDraw 引擎（Windows/macOS/Linux 兼容）**：整篇 LaTeX 论文全局统筹（Figure 1/实验图/Banded 色带实验表/附录）、TeX pt 精确栏宽活字排版（`figkit.py` + `printpage.py` 自动嵌入 `Lexend`/`Roboto Serif`）、多模型并行竞稿与 PDF 印刷级字体/字号/碰撞质检（`figcheck.py`）<br>4. **2D 纯矢量图**：`draw.io` 四套科研模板 + `HTML5+SVG` 纯矢量分块精绘（`rasters == 0` PDF 导出）+ 持续扩充的视觉风格图鉴库<br>5. **Blender 5.2/5.3**：无头建模、Cycles/EEVEE 渲染、色彩管理与几何/材质自动化 QA 门禁<br>6. **AI 位图与抠图**：图像生成/局部重绘 + `remove_chroma_key.py` 边缘去溢色透明抠图 |
| **[`anzk-ppt`](./anzk-ppt/SKILL.md)** | 学术答辩与项目路演 PPT 精修规范 | 锁死模板主色与「1 主色 4 阶梯 + 1 强调色」顶刊色板（内置钴蓝/Lancet/Nature NPG/冷灰蓝）、450 DPI Matplotlib 括号增量柱图与三线表、原生 OOXML 3D 悬浮卡片/视口机壳、`Noto Sans SC`/`DengXian` 字体避坑、PowerPoint COM 导 PDF + `pymupdf` 像素级验收闭环 |
| **[`anzk-Paper2Poster`](./anzk-Paper2Poster/SKILL.md)** | 学术论文转国际会议海报（Paper2Poster） | 基于源论文提取核心指标与图表，输出高可读性海报文案包（`poster_brief.md`、`poster_copy.md`、`poster_layout.md`、`poster_runbook.md`）及 `Paper2Poster` 可执行 `poster.yaml` 样式与运行命令 |

---

## 目录结构

```text
anzk-skills/
├── anzk-writing/
│   └── SKILL.md                          # 写作、学术润色、反防御叙事与去 AI 味主规范
├── anzk-ppt/
│   └── SKILL.md                          # 答辩/路演 PPT 色彩、450 DPI 图表、OOXML 3D 与验收规范
├── anzk-picture/
│   ├── SKILL.md                          # 科研绘图与质检六合一主入口
│   ├── agentfiguregallery/               # 内置 AgentFigureGallery 轻量 CLI、Web 选图看板与 Nature 10 图型模板
│   ├── paperbanana/                      # 内置 PaperBanana 五智能体可执行子引擎
│   ├── paperdraw/                        # 内置 PaperDraw 论文图表/LaTeX 表格引擎、开源字体与 figcheck 质检套件
│   ├── scripts/                          # draw.io 模板、HTML+SVG 纯矢量导出、Blender 无头渲染/QA、色键抠图脚本
│   ├── references/                       # NeurIPS 2025 方法图/统计图指南、视觉风格图鉴库、Blender 5.x 迁移速查等
│   └── assets/                           # 内置版式 JSON 示例、Tabler 矢量图标库与沉淀风格样图
└── anzk-Paper2Poster/
    ├── SKILL.md                          # 论文转学术海报主规范
    ├── agents/openai.yaml                # Agent 界面默认入口配置
    └── references/                       # 海报默认尺寸版式、交付物清单与调用示例
```

---

## 快速安装

### 方式一：安装到全局 `.agents/skills` 目录（推荐，Antigravity / Codex 等自动识别）

**macOS / Linux (Bash):**
```bash
git clone https://github.com/NFAZK/anzk-skills.git
mkdir -p ~/.agents/skills
cp -r anzk-skills/anzk-* ~/.agents/skills/
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/NFAZK/anzk-skills.git
New-Item -ItemType Directory -Force -Path "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force .\anzk-skills\anzk-* "$HOME\.agents\skills\"
```

*(若使用 Claude Code，也可将上述目标路径替换为 `~/.claude/skills` 或创建目录软链接。)*

### 方式二：通过 `skills` CLI 安装

```bash
npx skills add NFAZK/anzk-skills
```

---

## 可选运行环境与外部依赖

`anzk-writing` 与 `anzk-Paper2Poster` 为**纯规范零依赖技能**，复制即用；`anzk-picture` 与 `anzk-ppt` 在执行本地自动化渲染与验收脚本时，可按需配置以下工具：

1. **Python 基础绘图、印刷排版与矢量导出（`anzk-picture` / `anzk-ppt`）**
   - Python 3.11+，`matplotlib`、`pillow`、`pymupdf`、`fonttools`、`python-pptx`
   - `PaperDraw` 矢量打印（`paperdraw/scripts/printpage.py`）自动检索本机 Chrome / Chromium / Edge；LaTeX 表格独立编译与整页嵌入预览（`onpage.py`）需可选安装 `tectonic` 或 `latexmk`
   - 纯矢量 `HTML5+SVG → PDF`（`scripts/render_svg_pdf.py`）需安装 `playwright` 及 Chromium：`pip install playwright pymupdf && playwright install chromium`
2. **PaperBanana 子引擎 CLI（`anzk-picture/paperbanana/`，可选）**
   - 安装依赖：`uv pip install -r anzk-picture/paperbanana/requirements.txt`
   - 配置环境变量 `OPENROUTER_API_KEY` 或 `GOOGLE_API_KEY`（请勿将真实密钥提交至版本库）
3. **AgentFigureGallery 16,341 张完整顶刊参考库（`anzk-picture/agentfiguregallery/`，可选）**
   - 安装内置 CLI 并拉取外部 16k 图库（图库通过 `AGENT_FIGURE_GALLERY_ROOT` 外部存放，不污染 Git 仓库）：
     ```bash
     pip install -e anzk-picture/agentfiguregallery
     export AGENT_FIGURE_GALLERY_ROOT="$HOME/AgentFigureGallery-KB"
     agentfiguregallery setup --pack full-public --manifest-url https://huggingface.co/datasets/dsadd4/AgentFigureGallery/resolve/main/resource_manifest.json
     ```
4. **Blender 三维渲染与 QA（`anzk-picture`，可选）**
   - Blender 5.2 LTS / 5.3+（脚本自动检索常见安装路径，也可通过环境变量 `BLENDER_EXE` 指定可执行文件）

---

## 日常触发示例

- **论文/报告润色（`anzk-writing`）**：
  > “用 `anzk-writing` 把这段引言改写成学术短句，去掉 AI 套话和自我削弱表达，保留全部实验数值。”
- **科研架构图与统计图（`anzk-picture`）**：
  > “按 `anzk-picture` 里的 NeurIPS 2025 规范（或 `visual-style-gallery.md` 的 Style 01 莫兰迪闭环风格）把这段方法画成纯矢量架构图，导出 PDF 和 450 DPI PNG。”
- **答辩与路演 PPT（`anzk-ppt`）**：
  > “按 `anzk-ppt` 规范精修这份答辩 PPT，锁死高校钴蓝色板，把对比图重绘成 450 DPI 带括号增量的顶刊柱状图并做逐页渲染自检。”
- **论文转会议海报（`anzk-Paper2Poster`）**：
  > “用 `anzk-Paper2Poster` 把这篇 `paper.pdf` 整理成 48×36 英寸的学术海报文案包、版面布局方案和 `poster.yaml`。”

---

## 致谢与来源声明

本仓库对各开源项目的原创工作做明确归属标注：
- `anzk-picture` 中的 *Nature* 系交互参考图库控制器与 10 类图型模板整理自 **[Dsadd4/AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery)**（MIT）；五智能体论文插图子引擎与 NeurIPS 2025 审美指南整理自 **[dwzhu-pku/PaperBanana](https://github.com/dwzhu-pku/PaperBanana)**（Apache-2.0）；整篇论文图表/LaTeX 表格编排与 `figkit`/`figcheck` 印刷质检子引擎整理并做 Windows 跨平台适配自 **[xzx34/PaperDraw](https://github.com/xzx34/PaperDraw)**（Apache-2.0，内置 `Lexend`/`Roboto Serif` 字体遵循 SIL OFL 1.1，TrustGen 参考样图遵循 CC BY 4.0）；`draw.io` 模板体系源自 `scibox-diagram`；内置线性图标来自 **[Tabler Icons](https://tabler.io/icons)**（MIT）。
- `anzk-Paper2Poster` 改名并适配自 **[Paper2Poster/Paper2Poster](https://github.com/Paper2Poster/Paper2Poster)** 官方 `skills/` 模块。
- `anzk-writing` 中的 AI 写作痕迹核查吸收整合了 **[blader/humanizer](https://github.com/blader/humanizer)** 的公开分类经验。

## License

除第三方子模块遵循其各自原始开源许可证（见 [`LICENSE`](./LICENSE) 说明）外，本仓库整理与原创规范部分采用 [MIT License](./LICENSE) 开源。
