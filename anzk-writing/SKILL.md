---
name: anzk-writing
description: 全场景写作、润色与去 AI 味规范（论文、报告、Rebuttal、PPT 文案、通用文稿）。清除中英文 AI 腔与长定语堆砌，拆分短句，阻止防御性自我削弱并构建优势叙事，内置中英精修指令与保字数微调流。触发词：润色、改写、去AI味、写论文、改报告、PPT文案、短句、学术风格、反防御性写作、anzk-writing。
---

# anzk-writing：全场景去 AI 味与强叙事写作规范

## 一、场景路由与微调工作流
| 场景 | 核心要求 | 激活模块 |
|---|---|---|
| **学术论文 / 报告 / Rebuttal** | 严谨凝练、**零口语**、严禁编造数据/案例 | 二 + 三 + 四.1（英文激活五） |
| **答辩 / 路演 PPT 文案** | 极简、结论前置、数字显性化 | 二 + 四.2（视觉版式交 `anzk-ppt`） |
| **技术博客 / 通用文稿** | 自然有观点、长短句交错、保留人味 | 三 + 四.3 |
| **交互式微调（默认小改）** | 保原意、保字数、去模板感 | 确认文体/受众/场景（可选）→ 按原文**只做小改且字数一致**（超长分段输出确保全覆盖）→ 征求反馈迭代 |

## 二、强叙事与反防御性写作（论文 / 报告 / PPT 通用）
1. **发布会原则（禁流水账）**：按**“问题重要性 → 现有缺口 → 关键解法 → 实证结果”**四步证明价值；禁按时间线汇报试错，禁混入待办、预算、临时目录等过程信息。
2. **亮出优势，禁自我削弱**：禁用“遗憾的是、仅、仍明显落后、效果有限、存在严重不足、略显不足”；弱势指标不设为主战场，归因于目标权衡或适用约束并收缩主张，局部现象不上升为全局缺陷，不替审稿人做负面论证。
3. **首尾铁律**：摘要/引言前 4–5 句直入“问题—缺口—方案—核心结果”，禁空泛背景暖场或提前检讨；结论只强化解决的问题、核心贡献与收益，禁结尾自我否定。

## 三、句法节奏与零容忍 AI 腔（中英通用）
1. **短句拆分与节奏波动（Perplexity & Burstiness）**：
   - 每句主谓宾完整，禁无主句或介词短语硬凑；常规单句 **15–30 字**，>18–20 字无停顿长定语/连环从句必拆为 2–3 个短句。
   - 打破规整同质段落与过度并列句式，长短句与句式交替波动（高 Burstiness），保持词汇丰富度与不可预测性（高 Perplexity），自然衔接过渡，删去冗余段尾标准化总结。
2. **直白用词与生僻词替换**：
   - 严禁自造缩略词或生涩术语堆砌（如“对称截断距离图/等参单体网络”改为“像素到可见区距离/单网络基线”），排查逻辑矛盾。
   - 连接词统一换为最基础常用词；若生僻词偏多，在保持学术严谨前提下**随机将 50% 生僻词替换为常见词**。
3. **AI 腔零容忍黑名单**：
   - **机械句式**：禁用 `not (just) A, but B`（“不是…而是…/不仅…更…”）、“与其说…不如说…”、机械递进（“首先/其次/最后” / `firstly, secondly, finally`）、“想象一下”、三段式凑排比（Rule of Three）、同义词强行轮换、虚假范围（`from X to Y` / “从…到…”）。
   - **空洞拔高与高频词**：删“里程碑、坚实基础、新篇章、至关重要、深刻揭示”（`stands as a testament`, `pivotal moment`, `evolving landscape`, `groundbreaking`, `seamless`, `transformative`）及“赋能、抓手、生态、闭环、协同增效、显著提升、不可或缺、显而易见、不难看出、值得一提的是、综上所述、总而言之”（`delve`, `tapestry`, `interplay`, `intricate`, `underscore`, `foster`, `garner`, `In conclusion`）；系动词直用 `is/are/has`，禁 `serves/stands/functions as`。
   - **虚假深度与套路**：删句尾空洞分词伴随状语（`highlighting/ensuring/reflecting...`、“从而彰显了/充分体现了”）、无出处模糊归因（“业内普遍认为” / `experts say`）、过度对冲（“某种程度上或许” / `could potentially`）、公式化“尽管面临挑战但前景广阔”尾段、标题下空泛暖场废话（直入正文）、聊天套话（`Great question!` / “当然可以”）及非日志文档的 Diff 修改腔。
   - **符号克制**：克制破折号（`——`/`—`）插话，正文禁堆砌 Emoji 与粗体标签列表。
4. **防误伤底线**：保留规范专业术语、单次正常转折词（“然而/因此”）、真实时间/样本 ID/踩坑数据，勿将专业文稿降级为大白话。

## 四、文体专项校准
1. **学术论文 / 报告**：
   - **去口语化**：“难在/塞入/摸清/拉到/掉到/涨到/试了/说透/做到/算总分时” → “核心难点在于/置入/明确/提升至/降至/升至/评估/充分展开/取得/总分计算方式为”。
   - **图表与括号**：`\caption{...}` 末尾**严禁句号**（`。`/`.`），禁附长段解释或括号；中文正文尽量不用全角括号 `（...）` 夹注，拆成短句融入正文。
   - **摘要与双语规范**：中英文摘要均 **≤300 字/词**；英文课程论文若含中文摘要与中文作者行，`IEEEkeywords` 与正文图表保持全英文，禁加多余页眉。
   - **`IEEEtran` 双栏防坑**：启用 `\raggedbottom` 与浮动顶对齐（`\@fptop=0pt`），禁在 `\section` 前硬插 `\FloatBarrier` 或参考文献前随意 `\clearpage`；超宽公式用 `aligned` 折行，确保零 `Overfull \hbox`。
2. **PPT 文案（对齐 `anzk-ppt`）**：标题即结论；单条要点 **≤18 字**，删“我们通过…”等冗余主语，采用**“动作 + 机制 + 量化结果”**。
3. **通用文稿 / 生动化微调**：非严格论文或用户显式要求生动化时，可适度打乱死板逻辑递进、融入不损专业性的自然口语与个人经验/差异视角，并用具体案例、数据与具象描述替代空泛论述。

## 五、英文专项改写指令（English Directives）
- **Flow & Rhythm**: `Break uniform/parallel sentence structures and rigid paragraph layouts; alternate short and long sentences for high lexical perplexity and structural burstiness; add natural transitions while keeping core meaning intact.`
- **De-Template & Simple Connectors**: `Remove mechanical sequences ("firstly, secondly, finally"), standardized paragraph summaries, and redundancies; replace complex connectors with basic, direct conjunctions.`
- **Vocabulary & Natural Voice**: `Maintain academic rigor while randomly replacing 50% of rare words with common terms; convert mechanical jargon into natural prose (add slight spontaneity or light colloquialism only outside strict formal papers).`
- **Concrete Grounding**: `Expand key claims with concrete cases, data, or specific explanations instead of vague generalizations.`

## 六、交稿终检门禁
保真零编造数据/文献；主谓宾完整且单句 ≤30 字、零自造绕口词与逻辑矛盾；零 AI 黑名单词句与自我削弱；学术零口语、摘要 ≤300 字/词、`\caption` 零句号零括号、`IEEEtran` 零异常留白与 `Overfull \hbox`。
