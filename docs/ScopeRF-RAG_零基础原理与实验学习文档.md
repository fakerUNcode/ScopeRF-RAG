# ScopeRF-RAG 零基础原理、抽象算法思想与 RTX 5080 实证学习文档

> 本文档面向希望从零透彻掌握 **作用域保真统一局部感受野框架（`ScopeRF-RAG`）** 的科研初学者与工程读者，严格遵循 `tech-orator` 的“主题主线贯穿、公式四问讲透、实验因果归因、文档演说与源码注释分离、100% 通用兼容 Markdown”准则。文中所有实测数据均严格采自 **NVIDIA GeForce RTX 5080 Laptop GPU（16 GB 显存）** 实测归档 [`week2_week3_gpu_rtx5080_results.json`](../deliverables/week2_week3_gpu_rtx5080_results.json)。

## 术语对照

| 缩写 / 术语 | 英文全称 | 中文译名 |
|---|---|---|
| RAG | Retrieval-Augmented Generation | 检索增强生成 |
| LLM | Large Language Model | 大语言模型 |
| SLM | Small Language Model | 小语言模型 |
| AMRF | Anisotropic Multi-Scale Receptive Field | 各向异性多尺度局部感受野 |
| MI | Mutual Information | 互信息 |
| MAD | Median Absolute Deviation | 中位数绝对偏差 |
| RRF | Reciprocal Rank Fusion | 倒数秩融合 |
| SCR | Scope-Closure Rate | 作用域闭合率（父条款锚点留存率） |
| ESR | Exception Survival Rate | 但书与例外条款留存率 |
| PFR | Polarity-Flip Rate | 压缩致真值极性反转率 |
| NLI | Natural Language Inference | 自然语言推理 |
| OOD | Out-of-Domain | 超纲或域外查询 |
| VRAM | Video Random Access Memory | 显卡显存 |
| BF16 | Brain Floating Point 16-bit | 脑浮点 16 位精度 |
| SOTA | State of the Art | 当前国际最先进水平 |
| WSL | Windows Subsystem for Linux | Windows 下的 Linux 子系统 |
| SSB | Silent Scope-Breaking | 静默作用域破坏 |

---

## 一、 全局主线定位：我们在解决什么问题？本阶段用什么方法解决？

在翻开任何一条数学公式之前，先用最通俗的“开卷考试”类比建立全局心智模型——**大模型做法律合同问答本质上分四步：把厚合同撕成小卡片（切分）→ 按考题翻找相关卡片（检索）→ 划重点删废话省字数（压缩）→ 看重点写结论（生成）**。下文所有公式与实验，都紧扣这条唯一主线：

- **课题总目标（终极问题）**：在商业合同、保密协议与合规法规这类**强结构、强约束规范性文本**的 RAG（Retrieval-Augmented Generation，检索增强生成）问答中，既要大幅压缩上下文长度（裁去 55%–70% 冗余字符以提速降噪），又要严守法律条款的逻辑真值不被篡改。
- **承接上一阶段的卡点（为什么必须做这一步）**：传统 RAG（Retrieval-Augmented Generation，检索增强生成）把“入库期切分”和“推理期压缩”当成两个互不通信的孤岛。结果在真实法律文档上频繁触发 **SSB（Silent Scope-Breaking，静默作用域破坏）**——也就是保留了语法通顺的主干权利句，却悄悄删掉了上位条款头或紧随其后的但书例外（如 `Provided, however` / `Except` / `但……除外`），导致下游 LLM（Large Language Model，大语言模型）自信地给出**真值完全相反**的合规结论。
- **本阶段的核心方法思想（一句话讲透策略）**：用一张显式、无监督抽提的**局部感受野作用域图**把切分和压缩缝合成统一闭环——入库期通过 AMRF（Anisotropic Multi-Scale Receptive Field，各向异性多尺度局部感受野）切分器无污染地切开条款并记录“父子管辖边”和“主句—但书绑定边”；推理期通过 `ScopeRF-MIC` 压缩器（或免训练外挂在 ICLR 2025 的 `Provence` 剪枝器上），在严格字符预算内把“主句 + 父条款头 + 绑定但书”作为不可拆分的原子束整体保留。
- **本阶段完成后，主线推进到哪里（启下）**：本阶段已在单卡 RTX 5080 上跑通真实公开基准 `LegalBench-RAG` 与 `ContractNLI` 的全链路验证，既拿到了但书留存翻倍、作用域安全翻 4 倍的正向实证，也诚实定位了外挂概率型剪枝器时的“固定加性偏置反噬”负结果边界，为下一阶段升级“置信度门控乘性加权”并泛化至医疗/金融领域铺平了道路。

---

## 二、 核心问题剖析与方法全景定位

为了回答“为什么直接堆砌 2024–2026 年的 SOTA（State of the Art，当前国际最先进水平）切分与压缩组件依然会在法律合同上翻车”，我们先用**方法全景定位卡**把新旧方案的底层分歧一次性摆在桌面上。

> **方法全景定位**：`ScopeRF-RAG` 是一套由“入库期作用域构图（`AMRFChunker`）+ 推理期作用域闭合压缩（`ScopeRFMICompressor`）”协作组成的端到端闭环，而非孤立调参补丁。

- **针对的科学痛点（Why）**：
  - **切分侧的结构涂抹与死分位数盲切**：对称滑窗语义切分将前后相邻句拼在一起编码，相邻窗口共享两句话；遇到新条款标题（如 `Section 4.2`）时，上一条尾部语义跨界渗入新标题（宛如把两道菜的汤汁倒进同一个碗里品尝），导致边界跳变被抹平；同时强行按 80% 百分位数一刀切，在同构列表上凭空制造伪断点，甚至把但书从主句身旁硬生生劈开。
  - **压缩侧的局部短视**：无论是依靠轻量 SLM（Small Language Model，小语言模型）逐句算分的孤立 MI（Mutual Information，互信息）剪枝，还是 ICLR 2025 提出的联合重排剪枝器 `Provence`，它们都只能看到孤立的单句相关性，完全不知道哪句是决定真值极性的但书或父标题。在 55% 压缩压力下，极易保留“允许提前 60 天通知解约”的主句、删掉“但 12 个月锁定期内禁止解约”的但书，直接诱发 SSB（Silent Scope-Breaking，静默作用域破坏）。
- **相对基线的核心增量（Delta）**：

| 核心设计维度 | 传统 SOTA（State of the Art，当前国际最先进水平）基线做法 | `ScopeRF-RAG` 核心做法 | 带来的统计与语言学改变 |
| --- | --- | --- | --- |
| 切分感知与边界判定 | 对称滑窗拼接重编码 + 固定 80% 百分位数切分 | 非对称门控 + 微/宏双尺度非重叠定向对比 + MAD（Median Absolute Deviation，中位数绝对偏差）鲁棒阈值 | 彻底消除标题处跨界污染（降至 `0.0%`），单次编码提速 `4.76×` |
| 切分与压缩的信息桥梁 | 无显式结构传递，切完即丢弃层级与但书依赖 | 无监督产出 `ReceptiveFieldMetadata` 与 `ScopeEdge`（`parent_of`、`proviso_of`）并随文本块进入索引 | 零额外训练即可让下游压缩器“看见”完整法律作用域图 |
| 压缩打分与筛选决策 | 绝对熵或孤立单句打分，逐句贪心塞满预算 | 感受野联合条件 MI（Mutual Information，互信息）评估 + 双向原子闭包束 + 子模去冗余 | 同等字符预算下守住父标题与但书，也可免训练外挂在 `Provence` 上 |
| 风险保护与诚实边界 | 缺乏极性反转专项诊断，只看字面重叠度 | 新增 SCR（Scope-Closure Rate，作用域闭合率）、ESR（Exception Survival Rate，但书与例外条款留存率）与 PFR（Polarity-Flip Rate，压缩致真值极性反转率）审计 | 既能定量衡量抢救效果，也能精准暴露强干扰场景下的外挂偏置风险 |

- **已知代价与适用边界（Trade-off & Boundary）**：当文档具备显式层级标题（如 `ARTICLE`、`Section`、`第X条`）与例外/否定约束（如 `Provided, however`、`Except`、`但……除外`）时，作用域闭合带来成倍增益；但在强干扰多文档 NLI（Natural Language Inference，自然语言推理）中，对外挂概率型剪枝器直接叠加固定加性偏置会误抬干扰段里的但书分数（详见第五章负结果剖析）。

---

## 三、 核心算法机制与四问讲透公式法

承接上一章的“两阶段断层”痛点，本章逐一拆解阶段一（入库期如何无污染切开并构图）与阶段二（推理期如何在预算内闭合压缩）的核心数学算子，并对每一条关键公式执行严格的**四问教学**与**对比手算**。

### 3.1 阶段一：AMRF（Anisotropic Multi-Scale Receptive Field，各向异性多尺度局部感受野）切分与鲁棒阈值

在入库切分阶段，判断相邻两个原子句 $i$ 与 $i+1$ 之间应不应该下刀切开，由**边界能量** $E(i)$ 与**动态红线阈值** $\tau$ 共同裁决：

$$
E(i) = \lambda D_{\text{fine}}(i) + (1 - \lambda) D_{\text{macro}}(i) + \gamma S_{\text{onset}}(i+1) - \eta S_{\text{bind}}(i, i+1)
$$

$$
\tau = \max\Big(E_{\text{floor}}, \; \text{median}(E) + k \cdot 1.4826 \cdot \text{MAD}(E)\Big)
$$

> **四问讲透**：这两条公式给切分器装上了“双尺度显微镜 + 结构红绿灯 + 抗异常红线”，专门在**不依赖任何人工金标**的前提下精准识别“该切的新条款”与“绝不能切的但书”。

1. **它是什么（零幽灵符号清单）**：
   - $E(i)$（无量纲实数）：第 $i$ 句与第 $i+1$ 句之间的“裂痕强度”，越大代表两句越不属于同一条款，越应该切开。
   - $D_{\text{fine}}(i)$ 与 $D_{\text{macro}}(i)$（范围 $[0, 2]$，无量纲）：在候选切缝 $(i \mid i+1)$ **严格左右不重叠**的微尺度（左/右半径 $r_{\text{fine}}=1$，遇但书时左侧扩至 $2$）与宏尺度（左/右半径 $r_{\text{macro}}=3$）定向余弦散度，计算式为 $1 - \cos(\mathbf{v}_L, \mathbf{v}_R)$。其中左右感受野向量通过 `Late-Pooling`（延迟池化——先对每句只编码 1 次，再在向量空间按衰减权重 $0.65^{\text{step}}$ 累加归一化）合成，且遇到新标题时硬截断门控，绝不跨标题采样。
   - $\lambda = 0.60$（无量纲权重）：微尺度与宏尺度散度的融合系数，既盯紧局部句间突转，又借助宏尺度过滤孤立过渡句抖动。
   - $S_{\text{onset}}(i+1)$（无量纲结构起始信号）与 $\gamma = 0.45$：当第 $i+1$ 句为一级章节标题（`h1`）时取 $1.0$，为普通子条款头（`item_header` 且前一句不是一级标题）时取 $0.9$，若紧跟一级标题则降至 $0.15$，其余正文取 $0$。
   - $S_{\text{bind}}(i, i+1)$（无量纲结构粘连胶水信号）与 $\eta = 0.35$：当第 $i+1$ 句是但书例外（如 `Provided, however` / `但……除外`）时取 $1.35$，连续代码块取 $1.20$，正文接代码块取 $0.95$，续接项取 $0.85$，同构规则行取 $0.50$，其余取 $0$。
   - $\tau$（无量纲切分红线）：整篇文档的自适应切分门槛。$\text{median}(E)$ 为全篇候选裂痕的中位数；MAD（Median Absolute Deviation，中位数绝对偏差）定义为 $\text{median}(|E - \text{median}(E)|)$，比标准差更能抵抗极端异常值干扰；$1.4826$ 是正态分布下将中位数偏差折算为标准差刻度的一致化常数；默认倍数 $k = 1.15$，安全底线 $E_{\text{floor}} = 0.38$。
2. **为什么这么设计，如果不这么做会怎样？（反面推演）**：
   - **为什么绑定项前用减号 `-` 而起始项前用加号 `+`**：起始符意味着新作用域开启，必须推高裂痕能量；但书虽然在语词上常出现“除外、不得”等与主句语义相反的词（导致余弦散度 $D_{\text{fine}}$ 偏高），却在法律效力上死死隶属于前一句，因此必须用减号强力拉低裂痕能量。
   - **反面推演（极端参数灾难）**：如果把粘连系数设成 $\eta = 0$（去掉但书胶水项），那么当主句写“允许解约”、紧接着的但书写“锁定期内绝对禁止”时，两句反义词会拉高语义散度，切分器就会精准地在但书前面一刀劈开，直接人为制造 SSB（Silent Scope-Breaking，静默作用域破坏）！反过来，如果把 $k$ 拉到极端大（如 $k = 5.0$）或去掉底线 $E_{\text{floor}}$，前者会导致整份合同粘成几千字巨块、检索向量彻底糊化，后者则会让高度同构的尺码/规则清单在极微小的波动处被切得支离破碎。
3. **它到底解决了什么问题？**：
   - 精准根治传统对称滑窗的三大顽疾：标题处语义涂抹（跨界污染）、但书与主句被拦腰劈断、以及每移动一句就把 3 句拼接重编码造成的 $3\times$ 以上神经网络推理浪费。
4. **对比数值手算与生活类比**：
   - **生活类比**：传统 80% 分位数切分像一台死板的裁纸机，哪怕送进来的是一整张不可分割的支票，它也要挑最弱的地方硬剪两刀；而带 $E_{\text{floor}}$ 保底和但书胶水项的 AMRF（Anisotropic Multi-Scale Receptive Field，各向异性多尺度局部感受野）像一位老练的法务助理——见到新章节号干脆利落翻页，见到“但是……除外”立刻掏出回形针把两句话别在同一页纸上。
   - **对比手算验证**（设当前合同全篇动态红线 $\tau = 0.42$，参数采用源码默认值 $\lambda=0.60, \gamma=0.45, \eta=0.35$）：

| 对比场景 | 输入参数值 | 逐项代入计算过程 | 最终 $E(i)$ | 与红线 $\tau = 0.42$ 比较与工程直觉 |
| --- | --- | --- | ---: | --- |
| 场景 A（新条款切换：`Section 4.1` 尾 → `Section 4.2` 标题） | $D_{\text{fine}}=0.50, D_{\text{macro}}=0.45, S_{\text{onset}}=0.90, S_{\text{bind}}=0$ | $0.60\times 0.50 + 0.40\times 0.45 + 0.45\times 0.90 - 0.35\times 0 = 0.30 + 0.18 + 0.405 - 0$ | `0.885` | `0.885 > 0.42` → **精准切开**；新条款独立成块且零跨界涂抹 |
| 场景 B（主句接但书：解约主句 → `Provided, however` 锁定期例外） | $D_{\text{fine}}=0.40, D_{\text{macro}}=0.30, S_{\text{onset}}=0, S_{\text{bind}}=1.35$ | $0.60\times 0.40 + 0.40\times 0.30 + 0.45\times 0 - 0.35\times 1.35 = 0.24 + 0.12 - 0.4725$ | `-0.1125` | `-0.1125 < 0.42` → **牢牢粘连不切**；反义但书被胶水项护住，同时写入 `proviso_of` 依赖边 |
| 场景 C（同构规则清单：连续两行格式相近的合规参数行） | $D_{\text{fine}}=0.10, D_{\text{macro}}=0.075, S_{\text{onset}}=0, S_{\text{bind}}=0.50$ | $0.60\times 0.10 + 0.40\times 0.075 + 0 - 0.35\times 0.50 = 0.06 + 0.03 - 0.175$ | `-0.085` | `-0.085 < 0.38`（低于底线 $E_{\text{floor}}$）→ **拒绝伪断点**，保护清单完整 |

---

### 3.2 阶段二：`ScopeRF-MIC` 感受野联合条件互信息与双向原子闭包

入库期构好了显式作用域图后，当用户发起提问、经混合检索召回前 $K$ 个文本块时，我们进入第二道核心关口：**如何在只保留 30%–45% 字符的严苛预算下，剔除废话却绝不误删父标题与但书？**

`ScopeRF-MIC` 通过以下三条核心算子完成从“孤立删句”到“作用域闭合子模优化”的跃迁：

$$
I(Q; u) = \max\Big(0, \; H(Q) - H(Q \mid u)\Big)
$$

$$
I_{\text{RF}}(Q; u) = (1 - w_{\text{rf}}) I(Q; u) + w_{\text{rf}} I\big(Q; \text{anchor}(u) \cup u\big)
$$

$$
\text{Utility}(u \mid S) = \frac{g(u) - \beta \cdot \text{Overlap}(u, S)}{\max\big(\text{len}(u)^{0.15}, 1\big)}, \qquad \text{入围时原子并入 } \mathcal{A}_{\text{scope}}(u)
$$

其中基础收益 $g(u)$ 在独立 SLM（Small Language Model，小语言模型）模式下为 $I_{\text{RF}}(Q; u) + \alpha \mathbb{I}_{\text{constr}}(u) + \delta \mathbb{I}_{\text{proviso}}(u)$，在外挂外部剪枝器（如 `Provence`）模式下则直接承接外部句级保留概率 $p_{\text{ext}}(u \mid Q)$ 并叠加保护项。

> **四问讲透**：这套压缩公式同时解决两件事——用**感受野联合互信息**看清缺少主语的短句价值，再用**双向原子闭包束**强制把“父标题—主条款—但书”绑定成不可拆散的预算整体。

1. **它是什么（零幽灵符号清单）**：
   - $H(Q)$ 与 $H(Q \mid u)$（单位：`bits`，比特）：由轻量 SLM（Small Language Model，小语言模型，如 `Qwen2.5-0.5B`）测得的问题 $Q$ 的平均词元负对数似然（除以 $\ln 2$ 转为比特）。$H(Q)$ 是不看任何资料时对问题的困惑度，$H(Q \mid u)$ 是先读完候选句 $u$ 后对问题**残余**的困惑度。
   - $I(Q; u)$（单位：`bits`）：单句条件 MI（Mutual Information，互信息），即读完 $u$ 后帮模型消除的困惑量；外层 $\max(0, \cdot)$ 防止噪声句产生微小负值扰乱排序。
   - $\text{anchor}(u)$ 与 $w_{\text{rf}} = 0.55$（无量纲权重）：$\text{anchor}(u)$ 是由阶段一 `ScopeEdge(parent_of)` 传入的上位父条款头（例如 `Section 4.1 Termination for Convenience`）；$I_{\text{RF}}(Q; u)$ 把“单句互信息”和“拼上父条款头后的联合互信息”按 `0.45 : 0.55` 融合。
   - $\mathbb{I}_{\text{constr}}(u), \mathbb{I}_{\text{proviso}}(u) \in \{0, 1\}$ 与 $\alpha = 0.18, \delta = 0.14$：分别指示 $u$ 是否含期限/金额/否定硬约束（如 `12 months`、`shall not`）或属于但书子句（仅当基础分跨过底噪门槛如 $0.02$ / $0.05$ 时才触发）。
   - $\text{Overlap}(u, S) = \frac{|\text{tokens}(u) \cap \text{tokens}(S)|}{\max(|\text{tokens}(u)|, 1)}$ 与 $\beta = 0.25$：衡量候选句 $u$ 与已选集合 $S$ 的词元重叠比例，构成**边际收益递减的子模去冗余惩罚**（重复的车轱辘话越选越扣分）。
   - $\max(\text{len}(u)^{0.15}, 1)$（字符长度缓和因子）：对超长啰嗦句子施加温和的长度折算（指数 `0.15` 避免过度偏袒极短残片）。
   - $\mathcal{A}_{\text{scope}}(u)$（双向原子闭包束）：一旦选中主条款 $u$，算法把 $\{u, \text{parent}(u), \text{proviso}(u)\}$ 打包成不可拆分的原子束一并校验字符预算并加入 $S$；反之若先选中但书，也反向拉入其修饰的主条款与父标题（若整个原子束略超剩余预算，则尝试回退至仅闭合父标题；仍超预算则跳过，严格守住总压缩率）。
2. **为什么这么设计，如果不这么做会怎样？（反面推演）**：
   - **为什么融合 $w_{\text{rf}} = 0.55$ 的父锚点联合互信息**：法律合同里的子句和但书经常惜字如金（例如 `Provided, however, not during the initial 12-month Lock-in Period.`），通篇不出现 `terminate` 或 `Section 4.1` 这类问题关键词。若设 $w_{\text{rf}} = 0$，孤立打分 $I(Q; u)$ 会严重低估它，导致还没轮到它就被预算淘汰。
   - **反面推演（极端参数灾难）**：如果关掉双向闭包 $\mathcal{A}_{\text{scope}}(u)$（即退化为 `IsolatedMI`），在 `r = 45%` 压缩预算下，实测真实 `LegalBench-RAG` 的 SCR（Scope-Closure Rate，作用域闭合率）会从 `71.4%` 暴跌至 `21.4%`，作用域安全率直接跌到 **`0.0%`**！另一方面，如果把加性保护项 $\alpha=0.18, \delta=0.14$ 盲目加到 `[0, 1]` 概率尺度的外部剪枝器上（且不加主句相关性高门槛门控），在强干扰多段文本里就会把低分干扰但书抬高越线——这正是我们在第五章实测中诚实捕获的负结果根源。
3. **它到底解决了什么问题？**：
   - 解决了“高熵无关术语霸占预算”、“短但书因缺主语被错杀”以及“只留主干删掉父标题/但书导致极性反转”三大压缩致命病灶，同时通过统一打分接口支持免训练外挂 ICLR 2025 的 `Provence`。
4. **对比数值手算与生活类比**：
   - **生活类比**：传统孤立删句就像为了给行李箱减重，把“降落伞背带”和“开伞拉环”分别称重打分，觉得拉环太小不起眼就扔了；`ScopeRF-MIC` 则是给“背带 + 伞包 + 拉环”套上同一个真空压缩袋——要么整包带上，要么整包不带，绝不拆散救命组合。
   - **对比手算验证**（以真实商业主服务协议 `Section 4.1` 提前解约问题在 `Qwen2.5-0.5B` 下的典型分值为例，设已选集合 $S$ 已包含主干条款，词重叠分别给定）：

| 对比场景 | 输入参数值 | 逐项代入计算过程 | 最终效用与入围动作 | 工程直觉（为什么合理） |
| --- | --- | --- | --- | --- |
| 场景 A（无关高熵生僻定义句） | $H(u)=6.1, I(Q;u)=0.05, I_{\text{RF}}=0.06, \text{len}=120$ | $g(u)=0.06$（无约束加分）；$\text{Utility} = (0.06 - 0) / 120^{0.15} = 0.06 / 2.05$ | `0.029` → **果断淘汰** | 绝对熵高达 `6.1 bits` 会骗过传统熵剪枝，但联合 MI（Mutual Information，互信息）一眼识破其无助于解题 |
| 场景 B（`Section 4.1` 主句 + 绑定 12 个月锁定期但书） | 主句 $I=1.45, I_{\text{RF}}=1.58, \alpha=0.18, \text{len}=110$；但书 $I=0.61, I_{\text{RF}}=1.39$ | 主句 $g=1.58+0.18=1.76$；$\text{Utility} = 1.76 / 110^{0.15} = 1.76 / 2.02$；命中后触发 $\mathcal{A}_{\text{scope}}$ 原子并入父标题与但书 | `0.870` → **整束原子保留** | 即使但书孤立互信息仅 `0.61`，借助联合评估与原子闭包，用极小字符代价彻底阻止结论反转 |

---

### 3.3 易混辨析：为什么“高绝对熵”绝不等于“高有用信息”？

很多初学者容易把香农信息论里的绝对熵、条件熵和互信息混为一谈。下面通过独立公式与顶层对照表一次性划清四者的本质边界：

$$
I(Q; u) \;=\; H(Q) - H(Q \mid u) \;\le\; H(Q), \qquad \text{而绝对熵 } H(u) \text{ 与用户问题 } Q \text{ 完全无关}
$$

| 概念 | 数学记号 | 物理含义 | 在法律 RAG（Retrieval-Augmented Generation，检索增强生成）压缩中的实测表现 | 生活类比 |
| --- | :---: | --- | --- | --- |
| 绝对熵 | $H(u)$ | 句子自身有多“出人意料”（生僻词或乱码最高） | 容易留下无关生僻条款，沙盒实测证据留存暴跌至 `23.1%`，作用域安全仅 `15.4%` | 课本里最冷僻的古诗，背下来却根本不考 |
| 条件熵 | $H(Q \mid u)$ | 读完句子 $u$ 之后，对问题 $Q$ **还剩下多少**困惑 | 数值越低，说明 $u$ 越能直接解答问题 $Q$ | 翻完参考法条后心里残余的疑惑 |
| 孤立互信息 | $I(Q; u)$ | 仅凭单句 $u$ 为问题 $Q$ 消除的困惑量 | 能抓中主句，但常丢父条款头，真实基准 SCR（Scope-Closure Rate，作用域闭合率）跌至 `21.4%` | 只撕下法条中间半句话带进考场 |
| 感受野联合互信息 | $I_{\text{RF}}(Q; u)$ | 连同上位锚点一起评估的信息增益 + 双向原子闭包 | 守住父标题与但书，SCR（Scope-Closure Rate，作用域闭合率）跃升至 `71.4%–100%` | 连带章节标题与但书整条完整剪贴 |

---

## 四、 RTX 5080 单卡全链路实证与科学因果归因

讲完抽象算法，回到最硬核的检验标准：**在真实公开法律基准与真实神经模型上，这些机制究竟带来了多大收益、又付出了什么代价？**

### 4.1 实验架构与显存预算（单卡 16 GB 零 OOM 复现）

整套实验在 WSL（Windows Subsystem for Linux，Windows 下的 Linux 子系统）环境中的 **NVIDIA GeForce RTX 5080 Laptop GPU（16 GB 显存）** 上开启 BF16（Brain Floating Point 16-bit，脑浮点 16 位精度）与**三阶段顺序显存卸载**完成（跑完一阶段立即清空显存再加载下一阶段），全程峰值 VRAM（Video Random Access Memory，显卡显存）控制在 52% 以内：

| 执行阶段 | 装载神经模型（BF16（Brain Floating Point 16-bit，脑浮点 16 位精度）） | 核心验证任务 | 实测峰值 VRAM（Video Random Access Memory，显卡显存） | 阶段耗时 |
| --- | --- | --- | ---: | ---: |
| **Stage A（切分与检索）** | `BAAI/bge-base-en-v1.5` | `LegalBench-RAG` 切分质量、跨界污染与 RRF（Reciprocal Rank Fusion，倒数秩融合）检索 | `528.6 MB` | `34.12 s` |
| **Stage B（作用域压缩）** | `Qwen/Qwen2.5-0.5B` + `naver/provence-reranker-debertav3-v1` | `Legal Sandbox EN` 帕累托曲线（$r \in \{0.30, 0.45, 0.60\}$）与 `LegalBench-RAG` 压缩对比 | `2,113.2 MB` | `84.15 s` |
| **Stage C（端到端裁判）** | `Qwen/Qwen3-4B` | `ContractNLI` 48 题多段强干扰法律裁判准确率与 PFR（Polarity-Flip Rate，压缩致真值极性反转率）审计 | `8,274.0 MB` | `32.22 s` |

### 4.2 核心实证图表与关键对比总览

下方三张独立高清图表直接由实测 JSON 生成（采用统一 Gemini 视觉色板），分别呈现 Stage A 切分质量、Stage B 真实基准压缩对比与 Stage C 端到端法律裁判审计：

![Stage A：LegalBench-RAG 切分质量对比（BGE-base · RTX 5080）](../deliverables/figures/fig2_stage_a_chunking.png)

![Stage B：真实 LegalBench-RAG GPU 压缩对比（r=45%，RTX 5080）](../deliverables/figures/fig1_legalbench_gpu_compression.png)

![Stage C：ContractNLI 端到端 Qwen3-4B 精度与反转率审计](../deliverables/figures/fig3_stage_c_pfr_audit.png)

### 4.3 实验现象背后的科学因果归因表

> **实验现象背后的科学因果**：逐项将 RTX 5080 实测数字映射回抽象算法机制与底层统计规律，同时正面交代已知代价与负结果边界。

| 观测到的实验现象（RTX 5080 实测数字） | 背后的核心算法机制 | 底层物理 / 统计因果解释 | 诚实代价或适用边界 |
| --- | --- | --- | --- |
| **Stage A 切分（`LegalBench-RAG`）**：`AMRF(LP)` 跨度完整率 `79.8%`（vs `SymSemantic` `49.5%`、`FixedChar` `11.9%`），严格边界 F1 `20.5%`（vs `5.1%` / `5.8%`），跨界污染 `0.0%`，耗时 `2.47 s` vs `11.75 s`（快 **`4.76×`**），无监督抽提 `86` 条但书边 | 各向异性左门控截断 + 但书强胶水绑定 + `Late-Pooling` 单次编码 | 消除了对称滑窗在标题处共享句子引发的语义涂抹，且把神经网络编码复杂度锁定在 $O(N)$，避免了滑窗长串重复推理 | 当前依赖双语正则识别角色，面对无编号隐式结构时仍有漏检；且 Stage A 中 `AMRF+Hybrid` 检索 `Hit@5`（`11.7%`）暂低于 `SymSemantic`（`17.5%`），需校正稀疏检索对短标题块的长度归一化 |
| **Stage B 压缩（真实 `LegalBench-RAG`，保留预算 `r=45%`）**：`Provence+ScopeRF` 相比原版 `Provence (ICLR 2025)`，证据留存 `35.1% → 42.3%`（`+7.2%`），SCR（Scope-Closure Rate，作用域闭合率）`39.3% → 71.4%`（`+32.1%`），ESR（Exception Survival Rate，但书与例外条款留存率）`40.0% → 80.0%`（**`2.0×`**），作用域安全 `7.1% → 28.6%`（**`4.0×`**） | 外部概率打分器抽象 + 双向原子闭包束 $\mathcal{A}_{\text{scope}}(u)$ | 原版 `Provence` 的交叉编码剪枝头天然偏爱与问句词面高度重合的主句，给短小父标题与反义但书打低分；外挂原子闭包束用极小字符代价将其强制拉回 | 真实公开基准长合同跨度长、检索阶段尚未全部召回所有上位锚点，导致绝对作用域安全上限仍受上游召回制约 |
| **Stage B 压缩（`Legal Sandbox EN`，`r=30%–60%`）**：`r=45%` 下 `AbsEntropy` 作用域安全仅 `15.4%`，`Provence` 仅 `23.1%`，`IsolatedMI` 为 `69.2%`，而 `ScopeRF-MIC` 与 `Provence+ScopeRF` 在全部三档预算均达 **`100.0%`**（外挂延迟仅增 `1.9 ms`） | 感受野联合条件 MI（Mutual Information，互信息）+ 预算内原子闭包 | 在结构清晰的双语协议中，绝对熵会掉进“高熵生僻词陷阱”，而联合互信息与原子闭包能以极低延迟实现零孤儿条款 | 沙盒样本结构规范度高于野生长合同，需与真实基准结果联合解读，避免过度乐观 |
| **Stage C 端到端裁判（`ContractNLI`，`Qwen3-4B`）**：`ScopeRF-MIC` 准确率 **`64.6%`**（反超全量 `NoCompression` 的 `58.3%` 达 `+6.3%`），PFR（Polarity-Flip Rate，压缩致真值极性反转率）`10.7%`（较 `IsolatedMI` 的 `14.3%` 降幅 `25%`，较 `AbsEntropy` 的 `21.4%` 降半），裁判延迟由 `142.4 ms` 降至 `84.5 ms`（**`1.69×`** 加速） | 条件互信息剔除无关干扰段 + 双向闭包护住限定语 | 裁去近 `58%` 商业干扰条款后，既缩短了自注意力计算长度，又缓解了下游 LLM（Large Language Model，大语言模型）的“长上下文注意力稀释”，实现“更短且更准” | 独立 `ScopeRF-MIC` 在 Stage C 压缩耗时 `359.5 ms`（因需调用小模型逐句算联合熵），总延迟仍可通过批处理并行进一步压低 |
| **Stage C 诚实负结果边界（强干扰多段 NLI（Natural Language Inference，自然语言推理））**：`Provence+ScopeRF` 准确率为 `60.4%`（低于原版 `Provence` 的 `64.6%`），PFR（Polarity-Flip Rate，压缩致真值极性反转率）升至 `17.9%`（原版为 `7.1%`） | 外挂模式下叠加的固定加性偏置（`+0.18` 约束 / `+0.14` 但书） | 当输入混入大量包含 `shall not` / `provided` 的**无关干扰条款**时，固定加性偏置会把 `Provence` 原本打低分的干扰但书（如 `0.15 + 0.32 = 0.47`）人为抬高到超过真实主句，挤占了宝贵预算 | **下一阶段首要改进点**：废除无门槛固定加性偏置，升级为“主句相关性置信度门控的乘性加权”，仅在主句高置信命中时触发闭合 |

---

### 4.4 真实端到端抢救案例剖析（`ContractNLI` 样本 `cnli_036`）

为了直观验证“作用域闭合如何拯救一次致命的合规误判”，下面对照真实测试样本 `cnli_036` 在不同压缩机制下的因果流转：

1. **输入假设与真实法律标签**：待判定命题为 *“Receiving Party may share some Confidential Information with some third-parties...”*，真实法律结论为 `contradiction`（协议第 4 条明令要求严格保密，禁止向第三方共享）。输入上下文由 1 段真实保密协议条款与 3 段商业干扰条款拼接而成。
2. **切分构图阶段**：`AMRFChunker` 在零金标前提下识别出 `Section 2. Governing Clause and Exceptions` 为父条款头，并将第 4 条严格保密义务与结尾的 `but in no case...` 强限定短语通过 `parent_of` 与 `proviso_of` 边牢牢绑定。
3. **压缩分岔与裁判反转**：在只保留 `45%` 字符的压力预算下：
   - **`IsolatedMI`（无闭包）**：逐句算分时留下了若干带 `Confidential Information` 字面的干扰句，却裁掉了严格保密限定作用域；下游 `Qwen3-4B` 据此输出 `entailment`（**发生致命极性反转：把“禁止共享”错判成“允许共享”**）。
   - **`ScopeRF-MIC`（有闭包）**：命中保密主干条款后原子锁入上位条款头与限定语，下游 `Qwen3-4B` 准确判定 `contradiction`，且单题裁判耗时比全量输入快了 **`1.69×`**（同样成功抢救了禁止复制样本 `cnli_037`）。

---

## 五、 深度反思与下一阶段演进桥梁

回到开篇的全局主线，本阶段已验证了“以统一局部感受野作用域图打通切分与压缩”的可行性，但面向顶会级通用论文（目标会议：ACL / EMNLP / SIGIR），仍须诚实直面三处局限并推进定向突破：

1. **外挂概率剪枝器的置信度门控升级（直击 Stage C 负结果）**：将固定加性偏置替换为 $g_{\text{gated}}(u) = p_{\text{ext}}(u) \cdot (1 + \eta_{\text{gate}} \cdot \mathbb{I}[p_{\text{main}} > \tau_{\text{gate}}])$，从数学根源上杜绝无关干扰段里的但书反客为主。
2. **从正则启发式走向轻量语义角色识别 + 检索长度校正**：用少量标注微调轻量句级角色分类器增强双语正则，覆盖无编号或跨段隐式例外；同步修复混合检索 RRF（Reciprocal Rank Fusion，倒数秩融合）中稀疏检索引擎对短条款标题的长度归一化偏差。
3. **扩大统计样本量与跨领域抽象**：将 Stage C 极性反转审计从 48 题扩展至全量 `ContractNLI` 检验统计显著性，并将法律“条款—主干—但书”抽象为通用**条件作用域图**，横向评测医疗临床指南禁忌（`MIRAGE`）与金融财报前提约束（`FinanceBench`）。

---

## 六、 源码导航索引（实现细节下沉至编程文件）

> 为保持本文档专注于“科学原理、抽象算法思想与实验洞察”的清晰演说，具体的类字段定义、张量维度处理与逐行实现细节均保留在对应源码文件中，可按需对照查阅与复现：

| 核心算法环节 | 对应源码文件 | 重点模块导读 |
| --- | --- | --- |
| 显式作用域图数据结构 | [`models.py`](../src/scoperf/models.py) | `ScopeEdge`（`parent_of` / `proviso_of`）、`ReceptiveFieldMetadata`、`Chunk` 数据模型定义 |
| 阶段一：各向异性多尺度切分 | [`amrf_chunker.py`](../src/scoperf/chunking/amrf_chunker.py) | 无监督角色识别、`Late-Pooling` 定向感受野计算、边界能量与 MAD（Median Absolute Deviation，中位数绝对偏差）阈值裁决 |
| 阶段二：作用域闭合压缩与外挂 | [`scope_rf_mic.py`](../src/scoperf/compression/scope_rf_mic.py) | 联合条件 MI（Mutual Information，互信息）评估、外部 `Provence` 接口适配、`_closure_bundle` 双向原子闭包与预算优雅降级 |
| 单卡 16GB 神经后端与裁判 | [`gpu_neural.py`](../src/scoperf/backends/gpu_neural.py) | `bge-base` 编码、`Qwen2.5-0.5B` 条件熵、`Provence` 剪枝头与 `Qwen3-4B` 首词元确定性法律裁判 |
| 全链路实验与 Gemini 图表/PPT 构建 | [`run_gpu_week2_week3.py`](../scripts/run_gpu_week2_week3.py) / [`build_mechanism_ppt.py`](../scripts/build_mechanism_ppt.py) | RTX 5080 三阶段顺序卸载复现脚本与消费 [`DESIGN.md`](../DESIGN.md) 的 Gemini 图表/PPT 生成器 |

### 一键复现速查

```bash
# 1. 运行全套单元测试（验证零回归与外部剪枝器静默作用域破坏修复）
python -m unittest discover -s tests -v

# 2. 复现单卡 RTX 5080 16GB GPU 全量三阶段实验（需在 CUDA 12.8+ 环境执行，约 2.5 分钟）
python scripts/run_gpu_week2_week3.py

# 3. 基于实测 JSON 重新生成 3 张 Gemini 风格高清图表与 13 页零基础机制 PPTX
python scripts/build_mechanism_ppt.py
```
