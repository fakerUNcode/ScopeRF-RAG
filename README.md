# ScopeRF-RAG: Scope-Preserving Unified Receptive Field for Legal & Normative RAG

> 本项目面向**强结构、强约束规范性文档**（Phase 1 聚焦商业合同、保密协议与合规条款，Phase 2 抽象为跨领域通用顶会研究），以统一的**局部感受野作用域图**打通“入库切分”与“推理压缩”两个孤岛，根治高压缩率下的**静默作用域破坏**问题。

## 术语对照

| 缩写 / 术语 | 英文全称 | 中文译名 |
|---|---|---|
| RAG | Retrieval-Augmented Generation | 检索增强生成 |
| SSB | Silent Scope-Breaking | 静默作用域破坏 |
| AMRF | Anisotropic Multi-Scale Receptive Field | 各向异性多尺度局部感受野 |
| MI | Mutual Information | 互信息 |
| RRF | Reciprocal Rank Fusion | 倒数秩融合 |
| SCR | Scope-Closure Rate | 作用域闭合率（父条款锚点留存率） |
| ESR | Exception Survival Rate | 但书与例外条款留存率 |
| PFR | Polarity-Flip Rate | 压缩致真值极性反转率 |
| NLI | Natural Language Inference | 自然语言推理 |
| LLM | Large Language Model | 大语言模型 |
| SLM | Small Language Model | 小语言模型 |
| BF16 | Brain Floating Point 16-bit | 脑浮点 16 位精度 |
| VRAM | Video Random Access Memory | 显卡显存 |

---

## 一、 全局主线定位：项目在解决什么问题？如何解决？

- **核心问题（为什么需要本项目）**：在法律合同与合规条款的 RAG（Retrieval-Augmented Generation，检索增强生成）系统中，现有切分器与剪枝器（如 `LLMLingua-2`、`EXIT`、`Provence (ICLR 2025)`）各自为战。高压缩率下频繁触发 **SSB（Silent Scope-Breaking，静默作用域破坏）**——保留语法通顺的主干权利/义务句，却误删上位条款头或紧随其后的但书例外（`Provided, however` / `Except` / `但……除外`），导致下游 LLM（Large Language Model，大语言模型）结论极性完全反转。
- **核心算法思想（统一局部感受野作用域图）**：
  1. **入库期切分（`AMRFChunker`）**：采用 AMRF（Anisotropic Multi-Scale Receptive Field，各向异性多尺度局部感受野）非对称门控 + 微/宏双尺度非重叠对比 + `Late-Pooling` 单次编码，避免标题处跨界污染，并无监督输出携带 `parent_of` 与 `proviso_of` 依赖边的结构元数据。
  2. **推理期压缩（`ScopeRFMICompressor`）**：用轻量 SLM（Small Language Model，小语言模型）计算感受野联合条件 MI（Mutual Information，互信息），在严格字符预算内执行“父条款头 + 主条款 + 绑定但书”的**双向原子闭包**；同时通过抽象打分接口支持**免训练外挂**在 `Provence (ICLR 2025)` 之上。
- **诚实边界与演进方向**：在强干扰多段 NLI（Natural Language Inference，自然语言推理）测试中，外挂 `Provence` 时叠加固定加性偏置会导致干扰段但书被错误抬高（使 PFR（Polarity-Flip Rate，压缩致真值极性反转率）升至 `17.9%`），下一阶段将升级为“主句相关性置信度门控乘性加权”并拓展至医疗与金融领域。

---

## 二、 RTX 5080 单卡 16 GB 核心实证速览

全部神经实验在单卡 **RTX 5080 Laptop GPU（16 GB，BF16（Brain Floating Point 16-bit，脑浮点 16 位精度）+ 顺序显存卸载，峰值 VRAM（Video Random Access Memory，显卡显存）8.27 GB）** 跑通，完整原始指标见 [`deliverables/week2_week3_gpu_rtx5080_results.json`](deliverables/week2_week3_gpu_rtx5080_results.json)：

| 实验阶段与对比项 | 核心实测数字 | 背后的核心算法机制与因果解释 |
| --- | --- | --- |
| **Stage A 切分（`LegalBench-RAG` · `BGE-base`）** | 跨度完整率 `79.8%`（vs `SymSemantic` `49.5%`、`FixedChar` `11.9%`）；跨界污染 `0.0%`；耗时 `2.47 s`（快 **`4.76×`**） | 各向异性左门控消除标题涂抹，但书强粘连防误切，`Late-Pooling` 单次编码压缩推理开销 |
| **Stage B 压缩（真实 `LegalBench-RAG`，`r=45%`）** | `Provence+ScopeRF` 较原版 `Provence`：证据留存 `35.1% → 42.3%`，SCR（Scope-Closure Rate，作用域闭合率）`39.3% → 71.4%`，ESR（Exception Survival Rate，但书与例外条款留存率）`40.0% → 80.0%`（**`2.0×`**），作用域安全 `7.1% → 28.6%`（**`4.0×`**） | 免训练双向原子闭包束强制救回被单句剪枝头低估的父标题与但书 |
| **Stage B 压缩（双语沙盒，`r=30%–60%`）** | `ScopeRF-MIC` 与 `Provence+ScopeRF` 全预算作用域安全均达 **`100.0%`**（单 `Provence` 在 `r=45%` 仅 `23.1%`，外挂仅增 `+1.9 ms`） | 联合条件互信息免疫无关高熵术语，原子闭包在结构清晰合同上实现零孤儿条款 |
| **Stage C 端到端裁判（`ContractNLI` · `Qwen3-4B`）** | `ScopeRF-MIC` 准确率 **`64.6%`**（反超全量 `NoCompression` 的 `58.3%` 达 `+6.3%`），延迟 `142.4 ms → 84.5 ms`（**`1.69×`** 加速），PFR（Polarity-Flip Rate，压缩致真值极性反转率）`10.7%`（较 `IsolatedMI` `14.3%` 降幅 `25%`） | 裁掉近 58% 无关干扰段缓解注意力稀释，闭包抢救 `cnli_036/037` 禁止共享/复制条款 |

---

## 三、 核心文档、视觉设计与演示成果导航

- **视觉设计系统（Google Gemini 风格单一真相源）**：[`DESIGN.md`](DESIGN.md)
- **13 页低密度机制 PPTX（Gemini 风格零基础重制版）**：[`deliverables/ScopeRF-RAG_核心问题与算法机制.pptx`](deliverables/ScopeRF-RAG_核心问题与算法机制.pptx)
- **零基础原理、公式四问与 RTX 5080 实证学习文档**：[`docs/ScopeRF-RAG_零基础原理与实验学习文档.md`](docs/ScopeRF-RAG_零基础原理与实验学习文档.md)
- **深度科研规划与 Phase 2 顶会路线图**：[`docs/research_roadmap.md`](docs/research_roadmap.md)
- **3 周阶段执行与实证验收报告**：[`docs/week1_to_week3_plan.md`](docs/week1_to_week3_plan.md)
- **前期历史 RAG（Retrieval-Augmented Generation，检索增强生成）复盘归档（原始保留）**：[`docs/RAG项目复盘.md`](docs/RAG项目复盘.md)

---

## 四、 项目目录结构与源码导航索引

```text
RAG-NLP/
├── README.md                                  # 项目总览、实证速览与快速复现指南
├── DESIGN.md                                  # Google Gemini 风格视觉设计规范（YAML 令牌 + 9 章节）
├── pyproject.toml                             # 包定义与可选依赖分组 ([gpu], [api], [dev])
├── requirements-gpu.txt                       # 单卡 16 GB 显存 (RTX 5080 Laptop) 神经基线环境依赖
├── configs/
│   ├── legal_sandbox_offline.json             # 零 API 离线法律沙盒快跑配置
│   ├── legalbench_rag_offline.json            # Week 1 真实 LegalBench-RAG 开发集离线验收配置
│   └── legal_gpu_16gb.json                    # 单卡 16 GB BF16 + 顺序显存卸载配置
├── deliverables/
│   ├── ScopeRF-RAG_核心问题与算法机制.pptx     # 13 页低密度 Gemini 风格零基础汇报 PPT
│   ├── week2_week3_gpu_rtx5080_results.json   # RTX 5080 三阶段全量实测原始 JSON 归档
│   └── figures/                               # 与 DESIGN.md 对齐的 3 张 240-DPI 独立高清图
├── docs/
│   ├── ScopeRF-RAG_零基础原理与实验学习文档.md # 零基础原理、公式四问与因果归因主文档
│   ├── research_roadmap.md                    # 前沿查重矩阵与 Phase 1 → Phase 2 演进规划
│   ├── week1_to_week3_plan.md                 # 3 周执行轨迹与实证验收报告
│   └── RAG项目复盘.md                          # 前期历史 RAG 底层原理复盘归档
├── data/
│   ├── legal_sandbox/                         # 内置中英文合同/合规条款沙盒与 24 题压力测试集
│   └── external/                              # LegalBench-RAG / ContractNLI 外部基准存放说明
├── src/scoperf/                               # 核心科研框架源码包
├── scripts/                                   # 实验运行、数据下载与 PPT/图表构建脚本
├── tests/                                     # 单元测试与零回归测试套件
└── outputs/                                   # 运行期临时实验输出目录
```

| 核心功能模块 | 对应源码文件 | 模块说明 |
| --- | --- | --- |
| 作用域图数据模型 | [`src/scoperf/models.py`](src/scoperf/models.py) | `ScopeEdge`、`ReceptiveFieldMetadata`、`Chunk` 与评测查询定义 |
| 阶段一：切分与构图 | [`src/scoperf/chunking/amrf_chunker.py`](src/scoperf/chunking/amrf_chunker.py) | 非对称门控、双尺度散度、`Late-Pooling` 与但书依赖边提取 |
| 混合检索融合 | [`src/scoperf/retrieval/hybrid_rrf.py`](src/scoperf/retrieval/hybrid_rrf.py) | 稠密向量与稀疏词频双路召回的 RRF（Reciprocal Rank Fusion，倒数秩融合） |
| 阶段二：作用域闭合压缩 | [`src/scoperf/compression/scope_rf_mic.py`](src/scoperf/compression/scope_rf_mic.py) | 联合条件互信息、`Provence` 免训练外挂接口与双向原子闭包 |
| 单卡神经推理后端 | [`src/scoperf/backends/gpu_neural.py`](src/scoperf/backends/gpu_neural.py) | `BGE-base`、`Qwen2.5-0.5B`、`Provence` 与 `Qwen3-4B` 确定性裁判 |
| 图表与 PPT 生成器 | [`scripts/build_mechanism_ppt.py`](scripts/build_mechanism_ppt.py) | 消费 [`DESIGN.md`](DESIGN.md) 令牌一键重建 3 张独立图与 13 页 PPTX |

---

## 五、 快速复现指南

### 1. 离线快速验证（零外部 API，CPU 秒级跑通）

```bash
# 运行全部单元测试（验证作用域闭合与历史零回归）
python -m unittest discover -s tests -v

# 运行法律合同与合规条款离线沙盒主实验
python scripts/run_legal_prototype.py --config configs/legal_sandbox_offline.json

# 运行原 rag-agent 60 题基准回归实验
python scripts/run_legacy_benchmark.py
```

### 2. 真实公开基准与单卡 16 GB GPU 复现

```bash
# 1) 下载 LegalBench-RAG (contractnli + cuad) 与官方 ContractNLI 极性集
python scripts/download_legalbench_rag.py --target data/external/legalbench_rag --subsets contractnli cuad --max-queries-per-subset 150

# 2) 运行单卡 16 GB RTX 5080 全量三阶段实验（安装依赖建议优先指定清华 TUNA 镜像）
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements-gpu.txt
python scripts/run_gpu_week2_week3.py

# 3) 基于实测 JSON 重新生成 3 张 Gemini 风格独立图表与 13 页 PPTX
python scripts/build_mechanism_ppt.py
```
