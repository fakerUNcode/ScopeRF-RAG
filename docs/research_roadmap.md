# ScopeRF-RAG 深度科研规划、前沿定位与 Phase 2 演进路线图

> **工作命题**：`ScopeRF-RAG: Scope-Preserving Unified Receptive Field for Chunking and Context Compression in High-Constraint Normative RAG`  
> **演进策略**：Phase 1（已完成 v0.1 实证闭环）聚焦“法律合同与合规条款”验证可复现机理 → Phase 2（2–4 个月）围绕已暴露的负结果边界定向升级，抽象为跨领域通用的顶会级论文成果（目标会议：`ACL` / `EMNLP` / `SIGIR` / `NAACL`）。

## 术语对照

| 缩写 / 术语 | 英文全称 | 中文译名 |
|---|---|---|
| RAG | Retrieval-Augmented Generation | 检索增强生成 |
| SOTA | State of the Art | 当前国际最先进水平 |
| LLM | Large Language Model | 大语言模型 |
| SLM | Small Language Model | 小语言模型 |
| SSB | Silent Scope-Breaking | 静默作用域破坏 |
| AMRF | Anisotropic Multi-Scale Receptive Field | 各向异性多尺度局部感受野 |
| MAD | Median Absolute Deviation | 中位数绝对偏差 |
| MI | Mutual Information | 互信息 |
| SCR | Scope-Closure Rate | 作用域闭合率（父条款锚点留存率） |
| ESR | Exception Survival Rate | 但书与例外条款留存率 |
| PFR | Polarity-Flip Rate | 压缩致真值极性反转率 |
| NLI | Natural Language Inference | 自然语言推理 |
| BF16 | Brain Floating Point 16-bit | 脑浮点 16 位精度 |
| VRAM | Video Random Access Memory | 显卡显存 |
| OOD | Out-of-Domain | 超纲或域外查询 |

---

## 一、 全局主线定位：我们在解决什么问题？用什么方法破局？

- **课题总目标（终极问题）**：解决高约束规范性文档（法律合同、临床诊疗指南、金融合规财报）在 RAG（Retrieval-Augmented Generation，检索增强生成）高压缩场景下的逻辑失真问题，让系统既能大幅削减上下文字符预算，又能守住条款真值极性不发生反转。
- **承接上一阶段的卡点（为什么必须重塑架构）**：调研 2024–2026 年国际 SOTA（State of the Art，当前国际最先进水平）发现，前沿切分器与压缩器各自为战——切分器在入库后丢弃了条款层级与但书依赖，下游压缩器只看单句相关性删词删句，频频引发 **SSB（Silent Scope-Breaking，静默作用域破坏）**。
- **本阶段的核心方法思想（统一抽象）**：将“局部感受野”从直觉比喻升级为可传递的**显式作用域图**（`ReceptiveFieldMetadata` + `ScopeEdge`）：入库期用 AMRF（Anisotropic Multi-Scale Receptive Field，各向异性多尺度局部感受野）切分器无监督构图；推理期用 `ScopeRF-MIC`（或零训练外挂在 `Provence` 上）执行双向原子闭包压缩。
- **Phase 1 到 Phase 2 的推进节点（启下）**：Phase 1 已在单卡 RTX 5080 上跑出完整正向证据与诚实负结果边界；Phase 2 将重点攻克强干扰多文档下的“置信度门控乘性闭包”并完成跨医疗/金融领域泛化验证。

---

## 二、 国际前沿调研（2024–2026）与防“无功而返”查重矩阵

在确立算法路线前，必须把创新精准锚定在**已被真实实验证伪的 SOTA（State of the Art，当前国际最先进水平）盲区**上，避免在拥挤赛道重复造轮子。

### 2.1 文本切分前沿瓶颈

| 代表工作 | 发表 / 年份 | 核心思想 | 在法律与合规文档上的真实短板 |
| --- | --- | --- | --- |
| `Late Chunking` (Jina) | 2024 / 2025 | 先对整篇长文做词元编码，再按切分边界做池化 | 解决“切分→向量指代漂移”，但**未向后续压缩阶段暴露条款层级与但书作用域图** |
| `LumberChunker` | EMNLP 2024 Findings | 迭代调用 LLM（Large Language Model，大语言模型）识别长叙事文本的主题转折点 | 面向小说叙事场景，推理成本高昂，且法律条款常呈现“用词相似但效力主体迥异”的结构特征 |
| `Meta-Chunking` | 2024 / 2025 | 基于轻量 SLM（Small Language Model，小语言模型）的困惑度与边际采样切分 | 仅捕捉局部自回归不确定性，面对嵌套条文时极易把主干条款与但书劈成两半 |
| `SymSemantic` / `Max-Min` | 2024–2025 | 基于相邻句向量余弦相似度与固定百分位数阈值切分 | 对称滑窗共享句子引发标题处跨界涂抹，且死分位数会在同构规则清单上制造伪断点 |

### 2.2 上下文压缩前沿瓶颈

| 代表工作 | 发表 / 年份 | 核心思想 | 在法律与合规文档上的真实短板 |
| --- | --- | --- | --- |
| `LLMLingua` / `LLMLingua-2` | EMNLP / ACL | 基于小模型困惑度或蒸馏词元分类器执行词级剪枝 | 词级删减极易误删短小却决定真值的否定词（`not` / `不得`）、但书词（`except` / `除外`）与章节限定头 |
| `EXIT` | ACL 2025 | 以“文档 + 问题”为条件并行做句级二分类抽取 | 不感知跨条款显式作用域依赖，高压缩率下仍频繁产生缺少上位限定的“孤儿条款” |
| `Provence` (NAVER Labs) | ICLR 2025 | 在交叉编码重排器上叠加剪枝头，实现重排与剪枝一体化 | 极强 SOTA（State of the Art，当前国际最先进水平）基线，但在法律文档上未施加作用域闭合约束，实测 `r=45%` 时但书留存跌至 `40.0%`、作用域安全仅 `7.1%` |
| `ACC-RAG` / `CORE-RAG` | EMNLP 2025 / ICML 2026 | 基于强化学习奖励动态控制压缩率 | 训练与调优代价高昂、强依赖目标域奖励信号，缺乏显式可解释的结构保真保证 |

---

## 三、 核心科研空白与统一方法思想

### 3.1 问题本质：四元作用域与静默破坏

在商业主服务协议、保密协议与数据合规法规中，一条条款的真实法律效力由**四元作用域**共同决定，缺一不可：

1. **上位条款头（Parent Scope）**：例如 `Section 6.2 Exceptions to Confidentiality` / `第四条 数据跨境例外情形`。
2. **主干义务或权利（Main Operative Clause）**：例如 `Either Party may terminate this Agreement with 60 days notice.`。
3. **但书与例外子句（Proviso / Exception）**：例如 `Provided, however, not during the 12-month Lock-in Period.` / `但……除外`。
4. **数值期限与否定极性（Numerical & Polarity Constraints）**：例如 `within 15 business days`、`shall not exceed 12 months`。

当切分器把四者拆散、或压缩器只留下第 2 项而裁去第 1 项与第 3 项时，生成的回答字面流畅却结论完全相反——这就是 **SSB（Silent Scope-Breaking，静默作用域破坏）**。

### 3.2 统一算法设计：两阶段共享局部感受野作用域图

> **方法全景定位**：`ScopeRF-RAG` 并非重造更庞大的黑盒模型，而是用显式作用域图把“无污染切分”与“作用域闭合压缩”打通成零训练可插拔闭环。

- **阶段一（入库期 `AMRF-Chunker`）**：采用非对称门控 + 微/宏双尺度非重叠定向余弦对比 + MAD（Median Absolute Deviation，中位数绝对偏差）鲁棒阈值定位条款边界，用 `Late-Pooling` 单次编码将算力锁在 $O(N)$，并无监督输出携带 `parent_of` 与 `proviso_of` 依赖边的结构化元数据。
- **阶段二（推理期 `ScopeRF-MIC` 与外挂闭包层）**：计算候选句连同父锚点的感受野联合条件 MI（Mutual Information，互信息），或在免训练外挂模式下直接消费 `Provence` 的句级保留概率，在字符预算 $B$ 内求解带双向作用域闭合约束的子模最大化问题：

$$
\max_{S \subseteq U, \, |S| \le B} \sum_{u \in S} \Big[ g_{\text{RF}}(Q, u) \Big] - \beta \cdot \text{Redundancy}(S) \quad \text{s.t. } u \in S \implies \mathcal{A}_{\text{scope}}(u) \subseteq S
$$

> **四问讲透核心优化目标**：为什么要在最大化收益的同时强加硬约束 $u \in S \implies \mathcal{A}_{\text{scope}}(u) \subseteq S$？

1. **它是什么（符号含义）**：$U$ 为召回的全部候选句集合，$S$ 为最终保留子集，$B$ 为字符预算上限；$g_{\text{RF}}(Q, u)$ 是候选句的感受野综合收益；$\beta \cdot \text{Redundancy}(S)$ 是词元重叠冗余惩罚；$\mathcal{A}_{\text{scope}}(u) = \{u, \text{parent}(u), \text{proviso}(u)\}$ 为与 $u$ 绑定的双向原子闭包束。
2. **为什么这么设计 & 反面推演**：如果不施加闭包约束（退化为纯贪心排序），高重合主句会抢光预算，导致短小但书被挤出，真实基准作用域安全率直接跌至 `0.0%–7.1%`；反之如果只做闭包而不设预算校验与冗余惩罚，系统又会被重复条文撑爆预算。
3. **解决什么具体问题**：在同等压缩率下把“父标题—主条款—但书”作为一个逻辑整体协同进退，防止割裂语义。
4. **对比直觉与数值手算**：假设预算为 `300` 字符，主条款长 `120` 字符（高分）、绑定但书长 `95` 字符（中分）、无关重复句长 `110` 字符（中高分）。无约束贪心会选“主条款 + 无关重复句”（总长 `230` 字符，但书被删导致结论反转）；闭包约束在选中主条款时原子打包拉入但书（总长 `215` 字符），用更短的文本保住完整法律真值。

---

## 四、 评测体系、单卡硬件方案与 Phase 1 实证沉淀

### 4.1 诊断指标体系与单卡 16 GB 算力约束

| 评测维度 | 对齐顶会标准指标 | 本研究核心诊断指标 |
| --- | --- | --- |
| **切分质量** | 边界 F1、`Pk` 错误率、`WindowDiff` | 跨度完整率、跨条款污染率、编码耗时与无监督但书边数 |
| **检索质量** | `HitRate@5`、`Recall@5`、`MRR@5`、`NDCG@5` | 字符级最小证据覆盖表现（对齐 `LegalBench-RAG`） |
| **压缩保真** | 文本保留率、信息密度增益 | SCR（Scope-Closure Rate，作用域闭合率）、ESR（Exception Survival Rate，但书与例外条款留存率）、作用域安全率 |
| **生成忠实** | `ContractNLI` 三分类准确率、推理加速比 | PFR（Polarity-Flip Rate，压缩致真值极性反转率） |

整套神经基线在 **NVIDIA GeForce RTX 5080 Laptop GPU（16 GB 显存）** 上采用 BF16（Brain Floating Point 16-bit，脑浮点 16 位精度）与阶段顺序卸载实现单卡零爆显存复现：Stage A（`bge-base-en-v1.5`）峰值 VRAM（Video Random Access Memory，显卡显存）仅 `528.6 MB`，Stage B（`Qwen2.5-0.5B` + `Provence`）峰值 `2,113.2 MB`，Stage C（`Qwen3-4B`）峰值 `8,274.0 MB`。

### 4.2 Phase 1 已验证的科学因果与诚实边界

| 关键实证发现（RTX 5080 实测） | 核心算法机制 | 科学因果与诚实边界 |
| --- | --- | --- |
| `AMRF(LP)` 在 `LegalBench-RAG` 达成 `79.8%` 跨度完整率、`0.0%` 跨界污染与 `4.76×` 编码提速 | 非对称门控 + `Late-Pooling` 单次编码 | 彻底消除滑窗涂抹与重复编码，但纯正则对无编号隐式但书仍有漏检，且混合检索对短标题长度归一化待调优 |
| `Provence+ScopeRF` 在 `r=45%` 下将但书留存 ESR（Exception Survival Rate，但书与例外条款留存率）翻倍（`40.0% → 80.0%`）、作用域安全翻 4 倍（`7.1% → 28.6%`） | 免训练外挂双向原子闭包解码 | 证明作用域闭合与 SOTA（State of the Art，当前国际最先进水平）重排剪枝器高度正交，仅增毫秒级解码开销 |
| `ScopeRF-MIC` 在 `ContractNLI` 上使 `Qwen3-4B` 准确率反超全量 `+6.3%`（`64.6%` vs `58.3%`）、提速 `1.69×`，并将 PFR（Polarity-Flip Rate，压缩致真值极性反转率）较 `IsolatedMI` 压降 `25%` | 感受野联合条件 MI（Mutual Information，互信息）+ 闭包 | 剔除无关商业干扰段同时缓解了大模型注意力稀释并守住保密限定语 |
| **负结果反思**：强干扰多段 NLI（Natural Language Inference，自然语言推理）上 `Provence+ScopeRF` 的 PFR（Polarity-Flip Rate，压缩致真值极性反转率）升至 `17.9%`（vs 原版 `7.1%`） | 外挂分支上的固定加性偏置（`+0.18/+0.14`） | 固定加性偏置在 `[0, 1]` 概率尺度上会过度抬升无关干扰段中的但书，直接指明了 Phase 2 升级置信度门控的核心切入点 |

---

## 五、 Phase 2 通用顶会论文转化路线

1. **算法定向升级（彻底闭环负结果）**：
   - 将外挂模式的固定加性偏置替换为“主句相关性置信度门控的乘性加权”，仅在主句高置信命中时激活闭包；
   - 引入轻量句级角色识别模型增强双语正则，覆盖隐式例外与跨段引用；
   - 接入 `LLMLingua-2` 与全量 `ContractNLI`（含 OOD（Out-of-Domain，超纲或域外查询）对抗评估）补齐统计学显著性检验。
2. **跨领域抽象为通用条件作用域图**：
   - 将法律“条款头 → 主干 → 但书”抽象为跨领域统一的**条件作用域图（Conditional Scope Graph）**，横向验证临床诊疗指南禁忌与剂量（`MIRAGE` / `MedRAG`）以及金融财报前提条件（`FinanceBench`）。
3. **确立两大可复现顶会主张**：
   - **Claim 1（独立统一框架）**：`AMRF + ScopeRF-MIC` 在同等压缩率下同步降低切分跨界污染与端到端极性反转率；
   - **Claim 2（正交即插即用外挂）**：将门控作用域闭合层零训练叠加在 `Provence` 与 `LLMLingua-2` 之上，在多领域高约束文档上取得一致的忠实度与但书留存增益。

---

## 六、 源码导航索引

> 详细实现与逐模块配置下沉至对应源码与配置文件中，方便对照路线图直接定位代码：

| 路线图核心模块 | 对应源码 / 配置文件 | 重点说明 |
| --- | --- | --- |
| 作用域图核心数据结构 | [`models.py`](../src/scoperf/models.py) | `ScopeEdge`、`ReceptiveFieldMetadata`、`RetrievalQuery` |
| 阶段一：切分与构图 | [`amrf_chunker.py`](../src/scoperf/chunking/amrf_chunker.py) | 各向异性门控、`Late-Pooling` 与但书绑定实现 |
| 阶段二：压缩与外挂闭包 | [`scope_rf_mic.py`](../src/scoperf/compression/scope_rf_mic.py) | 联合条件互信息、`Provence` 外挂与原子闭包解码 |
| 评测指标与 GPU 配置 | [`metrics.py`](../src/scoperf/benchmark/metrics.py) / [`legal_gpu_16gb.json`](../configs/legal_gpu_16gb.json) | 跨度完整率、闭合率、但书留存率指标与单卡 16 GB 实验配置 |
| 视觉设计规范与机制 PPT | [`DESIGN.md`](../DESIGN.md) / [`build_mechanism_ppt.py`](../scripts/build_mechanism_ppt.py) | Google Gemini 风格设计令牌、3 张独立高清图与 13 页低密度 PPTX 构建 |
