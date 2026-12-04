# 3 周阶段执行、RTX 5080 实证验收与复盘报告（`ScopeRF-RAG v0.1`）

> **阶段定位**：记录 `ScopeRF-RAG v0.1` 在 3 周内从“目录与离线沙盒定型（Week 1）”→“单卡 RTX 5080 神经基线与压缩帕累托实验（Week 2）”→“端到端法律裁判极性反转审计与反思闭环（Week 3）”的完整执行轨迹与实测门禁结果。所有 GPU 实测数字均直接溯源至 [`week2_week3_gpu_rtx5080_results.json`](../deliverables/week2_week3_gpu_rtx5080_results.json)。

## 术语对照

| 缩写 / 术语 | 英文全称 | 中文译名 |
|---|---|---|
| RAG | Retrieval-Augmented Generation | 检索增强生成 |
| SOTA | State of the Art | 当前国际最先进水平 |
| LLM | Large Language Model | 大语言模型 |
| SLM | Small Language Model | 小语言模型 |
| AMRF | Anisotropic Multi-Scale Receptive Field | 各向异性多尺度局部感受野 |
| MI | Mutual Information | 互信息 |
| RRF | Reciprocal Rank Fusion | 倒数秩融合 |
| SCR | Scope-Closure Rate | 作用域闭合率（父条款锚点留存率） |
| ESR | Exception Survival Rate | 但书与例外条款留存率 |
| PFR | Polarity-Flip Rate | 压缩致真值极性反转率 |
| NLI | Natural Language Inference | 自然语言推理 |
| BF16 | Brain Floating Point 16-bit | 脑浮点 16 位精度 |
| VRAM | Video Random Access Memory | 显卡显存 |
| SSB | Silent Scope-Breaking | 静默作用域破坏 |

---

## 一、 全局主线定位：3 周迭代在解决什么问题？如何步步推进？

- **课题总目标（终极问题）**：在单卡 16 GB 显存条件下，建成一套代码规范、基准扎实、可一键复现的法律合同与合规条款 RAG（Retrieval-Augmented Generation，检索增强生成）原型系统，用可量化证据验证“统一局部感受野作用域图”能否根治高压缩率下的 SSB（Silent Scope-Breaking，静默作用域破坏）。
- **为什么采用三周递进策略（反面思考）**：如果跳过 Week 1 的离线沙盒与数据清洗直接跑大模型 GPU 实验，一旦出现指标异常将无法分辨是“数据格式脏乱”“切分越界”还是“大模型提示词漂移”。因此必须先用零依赖离线沙盒锁定不变量，再用真实公开基准验真，最后接端到端 LLM（Large Language Model，大语言模型）裁判做极性反转审计。
- **三周推进主线（启下）**：Week 1 跑通离线基线与 `LegalBench-RAG` 数据管道 → Week 2 在 RTX 5080 上完成 `BGE-base`、`Qwen2.5-0.5B` 与 ICLR 2025 `Provence` 全量对比 → Week 3 接入 `Qwen3-4B` 完成极性反转审计与负结果反思，形成面向 Phase 2 通用论文的坚实底座。

---

## 二、 Week 1：基准固化与离线数据管道验收（已完成）

### 2.1 核心动作与解决的工程痛点

1. **框架解耦与零回归测试底座**：完成 `src/scoperf/`、`configs/`、`data/legal_sandbox/`、`scripts/` 与 `tests/` 分层架构，在内置中英文双语法律沙盒（`msa_nda_en.txt` + `data_compliance_zh.txt`，共 24 题，覆盖嵌套条款、但书例外、数值期限与对抗样本）上实现 CPU 秒级闭环验证。
2. **公开法律基准接入**：通过 `scripts/download_legalbench_rag.py` 接入真实 `LegalBench-RAG`（`contractnli` 与 `cuad` 子集，14 份真实商业合同、5,476 个原子单元与 200 道精确跨度标注题）及 962 条 `ContractNLI` 极性压力样本。

### 2.2 Week 1 验收门禁结果

| 验收维度 | 目标门禁 | 离线实测达成值 | 科学意义 |
| --- | --- | --- | --- |
| 数据管道加载耗时 | `< 10 s` | `0.18 s` | 证明数据预处理轻量高效，不成为实验瓶颈 |
| 切分跨度完整率（`AMRF` vs `FixedChar`） | 显著高于固定切分 | `77.1%` vs `12.2%`（跨界污染 `0.0%`） | 验证无监督非对称门控在零神经编码阶段即具备强大结构保真力 |
| 离线混合检索 RRF（Reciprocal Rank Fusion，倒数秩融合）`Hit@5` | 相对基线明显提升 | `5.5% → 12.0%`（翻倍） | 说明条款不被拦腰截断可直接改善稀疏与稠密融合召回 |
| 离线 45% 压缩预算闭合增益 | 闭合率与但书留存提升 | SCR（Scope-Closure Rate，作用域闭合率）`12.1% → 26.8%`（`2.2×`）；ESR（Exception Survival Rate，但书与例外条款留存率）`1.4% → 4.3%`（`3.1×`） | 在上 GPU 前已确认双向原子闭包机制逻辑闭环成立 |

---

## 三、 Week 2：RTX 5080 单卡神经基线与压缩帕累托实证（已完成）

### 3.1 硬件显存预算与零爆显存调度原理

在单张 **NVIDIA GeForce RTX 5080 Laptop GPU（16 GB 显存）** 上启用 BF16（Brain Floating Point 16-bit，脑浮点 16 位精度）与**阶段顺序显存卸载**：Stage A 跑完立即释放编码器显存，再装载 Stage B 压缩模型。为什么不把所有模型常驻显存？因为若同时常驻编码器、SLM（Small Language Model，小语言模型）、重排剪枝器与 4B 裁判，推理激活峰值会逼近甚至冲破 16 GB 红线；顺序卸载后实测 Stage A 峰值 VRAM（Video Random Access Memory，显卡显存）仅 `528.6 MB`（耗时 `34.12 s`），Stage B 双模型常驻峰值仅 `2,113.2 MB`（耗时 `84.15 s`）。

### 3.2 Stage A（切分）与 Stage B（压缩）实测验收表

> **机制对比直觉**：在真实 `LegalBench-RAG` 上，我们将保留预算定在 $r = 0.45$（相当于裁掉约 `56%` 文本），对比纯孤立打分、ICLR 2025 SOTA（State of the Art，当前国际最先进水平）基线 `Provence` 与叠加 `ScopeRF` 闭包层后的真实变化：

| 评测子项与对比方法 | 文本保留率 | 证据留存率 | SCR（Scope-Closure Rate，作用域闭合率） | ESR（Exception Survival Rate，但书与例外条款留存率） | 作用域安全率 | 单题压缩耗时 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `IsolatedMI`（`Qwen2.5-0.5B`，无闭包） | `44.6%` | `19.8%` | `21.4%` | `70.0%` | `0.0%` | `251.2 ms` |
| `ScopeRF-MIC`（`Qwen2.5-0.5B`，独立闭环） | `44.2%` | `26.3%` | `71.4%` | `70.0%` | `14.3%` | `442.2 ms` |
| `Provence`（ICLR 2025 原版） | `43.8%` | `35.1%` | `39.3%` | `40.0%` | `7.1%` | `143.5 ms` |
| **`Provence + ScopeRF`（免训练外挂闭包）** | **`44.1%`** | **`42.3%`** | **`71.4%`** | **`80.0%`** | **`28.6%`** | **`62.2 ms`** |

- **切分侧同步达标**：在 `BAAI/bge-base-en-v1.5` 真实向量上，AMRF（Anisotropic Multi-Scale Receptive Field，各向异性多尺度局部感受野）切分器将跨度完整率推至 `79.8%`（vs `SymSemantic` `49.5%`、`FixedChar` `11.9%`），严格边界 F1 升至 `20.5%`，跨界污染保持 `0.0%`，切分耗时由 `11.75 s` 压降至 `2.47 s`（**`4.76×` 提速**），并无监督抽提 `86` 条但书依赖边。
- **双语法律沙盒帕累托曲线（$r \in \{0.30, 0.45, 0.60\}$）**：在全部三档严苛预算下，`ScopeRF-MIC` 与 `Provence+ScopeRF` 的作用域安全率均稳定维持 **`100.0%`**，而原版 `Provence` 在 `r=45%` 时仅 `23.1%`，且外挂延迟增量低至 **`+1.9 ms`**（`50.0 ms → 51.9 ms`）。

---

## 四、 Week 3：端到端 `Qwen3-4B` 极性反转审计、案例剖析与诚实反思（已完成）

### 4.1 端到端极性反转的科学原理与计算直觉

为了防止指标停留在中间层，Week 3 接入本地 BF16（Brain Floating Point 16-bit，脑浮点 16 位精度）模型 `Qwen/Qwen3-4B`（峰值 VRAM（Video Random Access Memory，显卡显存）`8,274.0 MB`，耗时 `32.22 s`），采用确定性首词元对数概率比较（零采样随机性）评测 `ContractNLI` 48 题多段强干扰法律推理，并核算核心指标 PFR（Polarity-Flip Rate，压缩致真值极性反转率）：

$$
\text{PFR} = \frac{\text{全量输入答对、但压缩后答错的样本数}}{\text{全量输入答对的样本总数}}
$$

- **数值手算示例**：本次 48 题中全量未压缩（`NoCompression`）共答对 `28` 题（基线准确率 `28 / 48 = 58.3%`）。经 `AbsEntropy` 压缩后，原本答对的 28 题中有 `6` 题发生结论反转，因此其 $\text{PFR} = 6 / 28 = 21.4\%$；而经 `ScopeRF-MIC` 压缩后，仅 `3` 题反转，$\text{PFR} = 3 / 28 = 10.7\%$，反转风险直接减半。

### 4.2 Stage C 实测对照与因果归因表

| 压缩方案（保留预算 `r=45%`） | 实际保留率 | NLI（Natural Language Inference，自然语言推理）准确率 | PFR（Polarity-Flip Rate，压缩致真值极性反转率） | 反转题数 / 28 | 裁判耗时与加速比 | 因果归因与边界评价 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `NoCompression`（全量基线） | `100.0%` | `58.3%` | `0.0%` | `0` | `142.4 ms (1.00×)` | 含 3 段无关干扰条文，稀释大模型注意力 |
| `AbsEntropy`（绝对熵剪枝） | `39.9%` | `52.1%` | `21.4%` | `6` | `88.4 ms (1.61×)` | 保留生僻无关词、错杀关键限定句，精度大跌 |
| `IsolatedMI`（孤立互信息） | `43.1%` | `62.5%` | `14.3%` | `4` | `85.5 ms (1.67×)` | 剔除干扰段带来提速，但在 `cnli_036/037` 上因漏限定语发生极性反转 |
| **`ScopeRF-MIC`（独立闭环）** | **`42.4%`** | **`64.6%`** | **`10.7%`** | **`3`** | **`84.5 ms (1.69×)`** | 准确率反超全量 `+6.3%`、提速 `1.69×`，比孤立 MI（Mutual Information，互信息）少反转 `25%`，成功抢救 `cnli_036/037` |
| `Provence`（ICLR 2025 原版） | `42.1%` | `64.6%` | `7.1%` | `2` | `84.0 ms (1.70×)` | 交叉编码器在过滤合成强干扰多段方面抗噪力极强 |
| `Provence + ScopeRF`（固定加性偏置版） | `41.5%` | `60.4%` | `17.9%` | `5` | `86.8 ms (1.64×)` | **诚实负结果**：固定加性偏置（`+0.18/+0.14`）把干扰段中的但书错误抬高，挤占了真实主句预算 |

### 4.3 Week 3 交付定型与诚实反思清单

- **已达成的 v0.1 定型交付**：
  1. 完整可复现的科研代码框架与单元测试；
  2. 单卡 RTX 5080 全链路三阶段实测数据归档与高清图表；
  3. 基于 Google Gemini 视觉设计规范（[`DESIGN.md`](../DESIGN.md)）重制的 13 页低密度零基础易懂 PPTX（[`ScopeRF-RAG_核心问题与算法机制.pptx`](../deliverables/ScopeRF-RAG_核心问题与算法机制.pptx)）与零基础原理学习文档。
- **留给 Phase 2 的三大反思改进项**：
  1. 将外挂 `Provence` 时的固定加性偏置改造为**主句相关性置信度门控的乘性加权**，消除强干扰多段 NLI（Natural Language Inference，自然语言推理）中的误拉；
  2. 优化混合检索 RRF（Reciprocal Rank Fusion，倒数秩融合）对短条款标题的长度归一化，解决 Stage A 中 `AMRF+Hybrid` 召回暂低于 `SymSemantic`（`11.7%` vs `17.5%`）的问题；
  3. 扩大 Stage C 样本量至全量 `ContractNLI` 并拓展至医疗与金融跨领域基准。

---

## 五、 源码导航索引

> 三周全部实验脚本、评测配置与交付生成程序均位于仓库对应目录，便于逐项回溯与复现：

| 阶段与功能 | 对应源码 / 脚本文件 | 说明 |
| --- | --- | --- |
| Week 1 数据下载与离线验收 | [`download_legalbench_rag.py`](../scripts/download_legalbench_rag.py) / [`run_legal_prototype.py`](../scripts/run_legal_prototype.py) | 基准转换与沙盒 / 离线开发集运行入口 |
| Week 2–3 单卡 GPU 全链路实验 | [`run_gpu_week2_week3.py`](../scripts/run_gpu_week2_week3.py) / [`gpu_neural.py`](../src/scoperf/backends/gpu_neural.py) | Stage A/B/C 顺序显存卸载与真实模型推理 |
| 核心切分与压缩算法 | [`amrf_chunker.py`](../src/scoperf/chunking/amrf_chunker.py) / [`scope_rf_mic.py`](../src/scoperf/compression/scope_rf_mic.py) | 各向异性多尺度切分与双向原子闭包压缩 |
| 单元测试与历史回归 | [`test_legal_scoperf.py`](../tests/test_legal_scoperf.py) / [`test_legacy_framework.py`](../tests/test_legacy_framework.py) | 验证作用域闭合与历史 60 题基准零回归 |
| Gemini 风格图表与 PPT 构建 | [`build_mechanism_ppt.py`](../scripts/build_mechanism_ppt.py) / [`DESIGN.md`](../DESIGN.md) | 消费统一 Gemini 令牌生成 3 张高清图与 13 页低密度 PPTX |
