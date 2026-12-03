# 布局与布线（Place & Route, P&R）全量相关工作、数据集与真实数据源谱系调研（截至 2026.12）

> **调研范围**：截至 **2026 年 12 月**，面向自建顶会级芯片 P&R Benchmark / Agent 课题，全面遍历 **50+ 篇核心 P&R 论文（覆盖 LLM 底层源码进化、LLM/VLM Agent、传统 RL/Diffusion/解析求解器）** 与 **6 大谱系、30+ 公开数据集/竞赛底座**，逐一核清每份数据集的**真实电路来源、规模、文件格式、工艺节点（PDK）、官方下载入口与工程硬伤**。  
> **配套文档**：全局 9 大类 60 组芯片基准见 [`RELATED_WORK_SURVEY.md`](./RELATED_WORK_SURVEY.md) 与交互式网页 [`docs/index.html`](./index.html)。

---

## 一、P&R 全链条相关工作全景遍历（按技术范式 × 子阶段）

按照 AI 介入物理设计的深度，现有 P&R 工作严格分化为 **4 条技术主线**。先把这 4 条线的版图摸清，就能一眼看出哪里已经拥挤、哪里是真空白。

### 1.1 主线 A：LLM 驱动的 P&R 底层算法源码进化（Level 3 · 2025–2026 刚兴起的核心蓝海）

这一主线不再让大模型在工具外围调参数或挪单个多边形，而是让 **Coding Agent 直接读、改开源 EDA 引擎的 C++/Python/CUDA 算法源码**，编译后用真实物理指标闭环进化。截至 **2026 年 12 月**，全行业仅有 **5 篇单点方法论文**（外加 1 篇上游工艺映射对照），**尚无统一的跨引擎、防过拟合 Benchmark**：

| 工作 | 时间 / 会议 | 目标 P&R 阶段 | 修改的底层引擎与算法对象 | 使用的数据集 / 工艺 | 核心结果与局限 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[Global Placement Evo](https://arxiv.org/abs/2504.17801)**（港中文 / 北大） | 2025.04 | 全局布局（GP） | **`DREAMPlace 4.1`**（Python/C++/CUDA 初始化、预条件子、线搜索与自适应密度策略） | `ISPD 2005`（`adaptec1–4 / bigblue1–4`） | 相比 `DREAMPlace 4.1` 降 HPWL **5.0%–8.3%**（最高 **17%**）；但仍停留在 Bookshelf HPWL 指标，未验布线后真实 PPA |
| **[AuDoPEDA](https://arxiv.org/abs/2601.06268)**（UCSD ABKGroup） | 2026.01 | GP + DPO + Resizer | **`OpenROAD`** C++ 源码：`src/gpl`（全局布局）、`src/dpo`（全局交换器）、`src/rsz`（全局功耗回收） | `ORFS` 跨三工艺（`ASAP7`、`Nangate45`、`Sky130HD`） | 改 3 处 C++ 源码：ECP 降 **10.0%**、布线后真实线长 rWL 降 **5.96%**、总功耗降 **19.38%**；系单点方法展示，未发布标准化评测集 |
| **[GR-Evolve](https://arxiv.org/abs/2604.22234)**（ASU Vidya Chhabria 组 · [GitHub](https://github.com/ASU-VDA-Lab/GR-Evolve)） | 2026.04 | 全局布线（GR） | **`FastRoute 4.1` / `CUGR` / `SPRoute`** C++ 源码（多分辨率网格、拓扑构建、后处理重布） | `ORFS` 7 设计（`ASAP7 / N45 / Sky130HD`，1.5万–27万线网）+ `ICCAD 2019` | 经下游 `TritonRoute` 详细布线后真实线长降 **8.72%**，`ICCAD 2019` 全 0 Overflow；**重大局限**：为单电路特化过拟合（单次 12–24h），缺少 `Seen → Unseen` 隐藏大电路泛化验收 |
| **[OrderPlace / Order Matters](https://arxiv.org/abs/2606.08904)** | 2026.06 | 宏摆放序列排序 | 用 Proxy-Guided LLM Evolution 自动发现**宏单元摆放顺序启发式算法**（替代传统面积/连接度手写排序） | `ISPD 2005` / 宏摆放基准 | 证明“先摆哪个宏”会触发不可逆多米诺效应，进化出的排序策略稳定压过人工启发式；仅覆盖排序前置环节 |
| **[MacroAgent](https://arxiv.org/abs/2608.24946)** | 2026.08 | 宏合法化（Macro Legalization） | 用 LLM Agent 自动发现**规律性感知（Regularity-Aware）的几何轮廓（Contour）算法**（聚类→轮廓→模板匹配→簇间精修） | 混合尺寸芯片基准（对比 `DREAMPlace` 等） | 在宏对齐规律性、通道规整度与最终布线 PPA 上优于传统宏合法化器；聚焦合法化单点 |
| *对照：[MappingEvolve](https://arxiv.org/abs/2404.26591)*（CUHK 等） | DAC 2026 | 上游工艺映射 | `ABC` / `mockturtle` C++ 核心算子源码进化（Planner-Evolver-Evaluator 分层架构） | EPFL / IWLS 逻辑综合基准 | 证明顶会（DAC'26）高度认可“LLM 直接进化 EDA C++ 核心源码”范式 |
| **空白点：详细布线源码进化** | **截至 2026.12 仍为 0** | **详细布线（DR）** | **`OpenROAD TritonRoute` (`src/drt`)**（动态代价调度、Worker Box 拆线重布排序、拥塞感知过孔选择） | `ISPD 2018 / 2019` + 高密度 `ORFS` | **详细布线占后端总耗时 50%–80%，但至今 0 篇 LLM 源码进化工作触碰！** |

---

### 1.2 主线 B：LLM / VLM Agentic P&R 框架与评测基准（Level 1 外层调参 & Level 2 几何/脚本编辑）

2025–2026 年爆发最密集的区域。必须精确分清**哪些子方向已经扎堆、哪些仍卡在 Gen-3 低分**：

| 子方向 | 代表工作（时间 / 出处） | 介入方式（Agent 干什么） | 配合软件与工艺 | 模型真实表现与 2026.12 拥挤度 |
| :--- | :--- | :--- | :--- | :--- |
| **外层调参 / 跨阶段树搜索** | **[ORFS-Agent](https://arxiv.org/abs/2506.08332)**（UCSD, MLCAD'25）<br>**[PostEDA-Bench](https://arxiv.org/html/2605.06936v4)**（May'26, [GitHub](https://github.com/pengjas/posteda-bench)）<br>**[PDAgent-Bench](https://arxiv.org/html/2606.17253v6)**（Jun'26）<br>**[AgenticPD](https://arxiv.org/abs/2607.04758)**（CUHK, ASP-DAC'27, [GitHub](https://github.com/Flians/AgenticPD)）<br>**[OpenLayout-Bench](https://arxiv.org/abs/2611.18517)**（Nov'26, [GitHub](https://github.com/fenggev56/OpenLayout)） | 改 `config.mk` / Tcl 脚本、阶段超参、状态 Checkpoint 回溯分叉、读 STA/拥塞报告 | OpenROAD (`ASAP7/N45`)；商业 `Innovus/ICC2/PT` (`28nm`) | **已拥挤**；但多目标帕累托 PPA 仍很难（`PostEDA PPA-Multi` 仅 **20%**，`Opus 5` 负分），大芯片（`NVDLA-large / Open910`）仍难闭合时序 |
| **VLM / 推理宏摆放与布图** | **[PlaceReasoner-Bench](https://arxiv.org/abs/2609.21263)**（Sep'26）<br>**[VeoPlace](https://icml.cc/)**（Harvard+DeepMind, ICML'26）<br>**[Industrial Floorplanning / Nova-SI](https://arxiv.org/abs/2611.12048)**（Nov'26） | VLM 看版图视觉图 + 连接拓扑，输出宏坐标/朝向或子区域约束 | OpenROAD 全流程；`DREAMPlace`；商业 PG+布局流 | `PlaceReasoner-Beta` 降布线后 TNS **53%–61%**；但工业 99 宏 L 形 71% 高密度布图上 **`GPT-6 Astra` 仅 31.17/100**（局部拥塞死结） |
| **缓冲 / Sizing / 时钟树 / ECO** | **[BUFFALO](https://www.nvidia.com/)**（NVIDIA, ICCAD'25）<br>**[ResizerAgent](https://vlsicad.ucsd.edu/Publications/Conferences/428/c428.pdf)**（UCSD, MLCAD'26）<br>**[LLM-PO / Retrieve-Schedule-Reflect](https://arxiv.org/html/2603.13767)**（HKUST-GZ, MLCAD'26）<br>**[WaveletECO](https://arxiv.org/abs/2609.23444)**（Sep'26）<br>**[AgenticECO](https://arxiv.org/abs/2608.03738)**（Aug'26） | GRPO 生成缓冲树（BUFFALO）；RAG+反思调度 Sizing/VT/Buffer；最小扰动 ECO；3D-IC 键合缺陷重布 | OpenROAD `Resizer`；商业流；`TaiWei` 3D 流程 | `WaveletECO` 证明轨迹+偏好微调的 **9B 本地模型（79.65）击败 `GPT-6 Astra`（77.44）且成本仅 1/147**；`AgenticECO` 3D 缺陷清零 7/9 |
| **全局布线语义调优** | **[AlphaRoute](https://github.com/Kcbir/AlphaRoute)**（IEEE LAD'26） | SHAP 分解溢出网表 + 3D Dijkstra 子图迷宫布线 + 知识图谱约束下 LLM 动态调布线惩罚参数 | Python + RustWorkX，测 **`ISPD 2025`**（`Ariane / Mempool`） | 不直接改导线、保持确定性；在 `ISPD 2025 ARIANE` 上大幅压低溢出（但尚未接入 OpenROAD 真实时序重算与详细布线） |
| **残余 DRC 几何修复** | **[DAC26_DRC_Benchmark](https://github.com/ASU-VDA-Lab/DAC26_DRC_Benchmark)**（ASU, 2026）<br>**[PostEDA DRC-Bench](https://github.com/pengjas/posteda-bench)**（May'26）<br>**[EvoDRC](https://arxiv.org/html/2607.20019)**（Jul'26）<br>**[AgentDRC](https://arxiv.org/abs/2611.31876)**（Nov'26） | 拿 KLayout Python 脚本直接改 GDS 金属多边形、挪过孔以清零残余 DRC | 100% 开源：OpenROAD 生成初始违例 + KLayout + `ASAP7` | **4 篇高度扎堆**；合成 DRC 已 85%–95%，真实 OpenROAD 多步残余 DRC 仍极难（`PostEDA L2/3` **2%–25%**，`AgentDRC` pass@1 **30.4%**），但面对数千 DRV 治标不治本 |
| **端到端 RTL-to-GDS 含 P&R** | **[Build-A-Chip-Bench](https://chipagents.ai/research/build-a-chip-bench)**（NVIDIA/ChipAgents, Oct'26）<br>**[SILICA-Bench](https://openreview.net/)**（ICLR'27 sub）<br>**[CLOSER-Bench](https://arxiv.org/abs/2607.16632)**（Jul'26）<br>**[FluxBench](https://arxiv.org/abs/2607.17528)**（Jul'26） | 跨越 RTL + 综合 + P&R 全链条长程自主闭环 | OpenROAD (`N45/Sky130`)；商业 `DC + Innovus` | **`Build-A-Chip` 上 `Fable 5.1` 仅 16.6%、`GPT-6 Astra` 8.7%**（功能/GDS 65–85%，但 PPA 达标仅 10–25%）；`SILICA` 无系统 >1/3 题稳提 >5% PPA |

---

### 1.3 主线 C：传统专用 RL / Diffusion / 解析优化 P&R 核心谱系（理解 `DiversePlace` 所处坐标）

做 P&R Benchmark 必须清楚非 LLM 算法的 SOTA 天花板在哪里，否则无法设置合理的基线（Baseline）与评价指标：

| 阶段 | 代表方法与出处 | 核心机制 | 评测底座与关键结论 |
| :--- | :--- | :--- | :--- |
| **解析全局布局（工业/开源最强基线）** | **`RePlAce`**（UCSD, TCAD'19，OpenROAD `src/gpl`）<br>**`DREAMPlace 4.x / ABCDPlace`**（PKU 林亦波组, [GitHub](https://github.com/limbo018/DREAMPlace)）<br>**`AutoDMP`**（NVIDIA, ISPD'23）<br>**`HeteroPlace`**（PKU, 2025–26） | 静电场非线性优化 + GPU 加速（较 CPU 快 30×）；`AutoDMP` 结合多目标贝叶斯优化调 `DREAMPlace` 参数做宏摆放 | **几乎所有宏摆放/全局布局工作的必打基线**；UCSD TCAD'26（`MacroPlacement`）重评再次证明调优好的解析布局 + SA 在多组设计上仍强力竞争甚至击败早期 AlphaChip |
| **RL 宏摆放主线** | **`AlphaChip / Circuit Training`**（Google, Nature'21）<br>**`MaskPlace`**（NeurIPS'22）<br>**`ChiPFormer`**（ICML'23）<br>**`WireMask-EA / BBO`**（NeurIPS'23）<br>**`MaskRegulate`**（NeurIPS）<br>**`EfficientPlace`**（ICML）<br>**`LaMPlace`**（ICLR'25）<br>**`DiversePlace`**（HKUST 刘嘉顺/谢知遥/潘玲, **NeurIPS'26**, [arXiv:2611.34472](https://arxiv.org/abs/2611.34472)） | 从序列逐步摆宏（MaskPlace）→ 离线预训练迁移（ChiPFormer）→ 树搜索+RL（EfficientPlace）→ 跨阶段时序代理（LaMPlace）→ **质量门控 QD 多样性 + 课程视野 PPO（DiversePlace）** | `ISPD 2005`（HPWL 代理）为主，近年逐步补测 `ChiPBench` / `ariane133` OpenROAD 全流程；`DiversePlace` 靠多样候选库将 `ariane133` 优质产出率翻倍（`18.33% → 35.00%`），但单动宏坐标对 Fmax 提升幅度仍有限（`183.7 → 184.2 MHz`） |
| **扩散模型布局** | **`DiffPlace` / `ChipDiffusion`**（2024–2025）<br>**`Physics-Guided Geometric Diffusion`**（2026） | 去噪扩散同时生成所有宏坐标，引入能量/物理梯度引导，支持零样本迁移 | 解决序列 RL 误差累积问题，但在严格 0 重叠和复杂不规则阻挡下仍需强合法化后处理 |
| **详细布局 RL** | **`GPlaceRL`**（[arXiv:2610.06489](https://arxiv.org/abs/2610.06489), Oct'26） | 图注意力网络（GAT）+ PPO 在合法化网表图上做局部移动/交换 | 5 个基准降 HPWL 3.3%–32.9%；纯小模型，非源码进化 |
| **大规模 GPU 全局布线** | **`CUGR 2.0`**（CUHK）<br>**`SPRoute 2.0`**（Cornell）<br>**`InstantGR`**（CUHK, ICCAD'24, [GitHub](https://github.com/cuhk-eda/InstantGR)）<br>**`Hippo` / `RL-Route` / `metaRoute`**（ISPD'24 前三） | 3D 概率资源建模 + CUDA 并行迷宫布线 | 面向 `ISPD 2024`（5,000 万单元）与 `ISPD 2025`（百万级线网）的高性能参考实现 |
| **详细布线内部代价 RL** | **[Offline RL for TritonRoute](https://arxiv.org/html/2512.03594)**（Dec'25）<br>**[History-Aware LSTM CQL](https://arxiv.org/abs/2609.08232)**（Sep'26） | 针对 `TritonRoute` 写死的迭代代价权重（`drcCost / markerCost / fixedShapeCost / markerDecay`），用离线 RL（CQL+LSTM）每轮动态调度 | **`ISPD 2019` 提速 1.56×–3.01×**；OpenROAD 高密度布局（Util 0.62–0.80）残余 DRV 从 **15,767 猛降 92.29% 至 1,215**——直接指明了 `TritonRoute` 源码进化的巨大金矿！ |
| **3D-IC 物理设计** | **`FlexPlanner`**（3D 深度 RL 布图）<br>**`Open3DBench`**（NJU LAMDA, [arXiv:2503.12946](https://arxiv.org/abs/2503.12946)）<br>**`Pin-3D / RosettaStone 2.0`**（UCSD, `2601.17520`） | 双层堆叠（MoL / LoL）划分、3D 布局、混合键合过孔（HBT）建模与布线 | 揭示现有 2D `TritonRoute` 在 3D 非单调金属资源下极易 `DRT Fail` |

---

## 二、P&R 全部公开数据集、顶会竞赛与真实数据源谱系大摸底

做芯片 P&R 调研，最容易踩的坑是**搞不清每份数据集的格式和能力边界**（比如 `ISPD 2005` 是 20 年前的 Bookshelf 几何点框，**根本没有 RTL、没有工艺库 `.lib`、没有时序约束 `.sdc`，跑不了 OpenROAD 真实签核**！）。

下面按 **6 大谱系**，把学术界和工业界所有公开 P&R 数据集的**源头、规模、格式、PDK、获取方式与硬伤**彻底摸清。

---

### 谱系 1：经典学术物理设计竞赛（1990s–2019 · IBM / Mentor / Intel 工业脱敏网表）

这些数据集奠定了传统解析/RL 算法 20 年的评测基础，**务必区分 Bookshelf 纯几何格式 vs 真实 LEF/DEF 格式**：

| 竞赛 / 套件 | 真实数据来源（源头） | 典型电路与规模 | 文件格式 | 能测什么？ | 硬伤 / 使用避坑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`MCNC` / `GSRC`**（1990s–2000s） | 早年学术教学电路（`ami33/49`, `n100/200/300`） | 10–300 个矩形块 | 纯模块列表（`.blocks/.nets`） | 仅古早布图教学 | **彻底过时**，顶会严禁只测此集 |
| **`ISPD 2005`**（Placement） | **IBM ASIC 工业设计脱敏**（IBM Austin） | **8 题**：`adaptec1–4`、`bigblue1–4`（21.1万–**218万对象**，含固定/大宏） | **Bookshelf**（`.aux/.nodes/.nets/.pl/.scl`） | 仅几何 HPWL、重叠、RUDY 粗拥塞 | **无 RTL、无 LEF/DEF、无 `.lib/.sdc`，无法跑真实布线与时序 STA！** 只能做经典 HPWL 对照（`MaskPlace / DiversePlace` 主测集） |
| **`ISPD 2006`** & **`MMS`** | IBM ASIC 脱敏；`MMS`（Modern Mixed-Size）解锁了 `ISPD05/06` 中原本固定的宏使其可移动 | `adaptec5`、`newblue1–7`（84.3万–**250万对象**）；`MMS` 共 16 题 | Bookshelf | 密度受限布局、混合尺寸大宏布局 | 同上，缺真实工艺规则与时序签核 |
| **`ISPD 2011`** & **`DAC 2012`** | **IBM 工业高拥塞设计**（`superblue` 系列） | `superblue1–19`（50万–**130万单元**，高引脚密度与布线阻塞） | Bookshelf + 布线网格（`.route`） | 可布线性驱动全局布局（Routability-driven GP） | 仍无真实详细布线金属规则与门级时序 |
| **`ICCAD 2012 / 2014 / 2015`** | **IBM 工业时序设计**（`superblue` + 真实时序库） | `superblue1/3/4/5/7/10/16/18`（至 120 万单元，含 Multi-VT、Fence Region） | Verilog 网表 + `.lef/.def` + `.lib/.sdc` | **增量时序驱动布局**（Timing-driven Placement） | 经典时序布局标杆，但依赖旧版计时评测器（OpenTimer / UI-Timer） |
| **`ISPD 2015`**（Detailed-Routing-Driven Placement） | **Mentor Graphics + Intel / IBM** | `mgc_des_perf`、`mgc_fft`、`mgc_matrix_mult`、`mgc_pci_bridge32`、`mgc_superblue11/12/14/16/19`（含 Fence Region 与布线阻挡） | **标准 `LEF / DEF`** | 带围栏约束与详细可布线性的布局 | 首次大规模引入标准 `LEF/DEF` 详细布线约束，无原始 RTL |
| **`ISPD 2018`**（Initial Detailed Routing） | **工业 45nm / 32nm 设计**（含四核大设计） | **10 题**：`ispd18_test1–10`（至 **29万单元 / 18.2万线网**，含 M2–M4 阻挡与供电引脚） | **标准 `.lef` + `.def` + `.guide`** | **详细布线引擎（如 `TritonRoute`）黄金标尺** | 极干净、极适合测详细布线算法源码进化；无时序 `.lib/.sdc` |
| **`ISPD 2019`**（Advanced Detailed Routing） | 延续 ISPD'18 工业设计，新增多重曝光/复杂间距规则 | **10 题**：`ispd19_test1–10`（最大 `test10` 达 **90万单元 / 89.5万线网 / 16 宏**） | **标准 `.lef` + `.def` + `.guide`** | **超大规模详细布线速度、内存与 DRC 收敛** | **`TritonRoute` 算法界最硬通货！** 直接决定详细布线论文能不能中 DAC/ICCAD |
| **`ICCAD 2019`**（Global Routing） | 复用 `ISPD 2018 / 2019` LEF/DEF 去除 `.guide` | `ispd18/19_test1–10` | **标准 `.lef` + `.def`** | 全局布线（如 `CUGR / FastRoute / GR-Evolve`） | 经典 GR 标准测试集，2025 年起逐步被更大规模、带真实时序的 `ISPD 2025` 取代 |

---

### 谱系 2：2024–2026 新一代顶会工业级竞赛（大规模 + 真实 PDN 阻挡 + OpenROAD 签核 · 🔥 当前最稀缺优质底座）

这批赛题刚在 2024–2026 年由 **NVIDIA、Intel、UCSD、复旦、Synopsys、Cadence** 联合发布，**彻底解决了传统学术集“太小、缺时序、缺 PDN 阻挡”的痛点，且 LLM/Agent 圈几乎还没人封装**：

| 竞赛（主办方） | 公开仓库 / 获取地址 | 真实数据来源与规模 | 格式与工艺 | 官方评测与核心特点 |
| :--- | :--- | :--- | :--- | :--- |
| **`ISPD 2024`**<br>GPU/ML 大规模全局布线（NVIDIA） | `ispd.cc/contests/24/`；参考基线 [cuhk-eda/InstantGR](https://github.com/cuhk-eda/InstantGR) | 工业超大规模布局（最高 **5,000 万单元 / 50M cells**），含 `mempool_tile` 等 | 简化 3D 网格（`.cap` + `.net`） | 专攻 GPU 并行与极端拥塞可扩展性；不含真实时序 `.lib` |
| **`ISPD 2025`**<br>性能驱动大规模全局布线（NVIDIA + OpenROAD） | [liangrj2014/ISPD25_contest](https://github.com/liangrj2014/ISPD25_contest) | 4 大开源工业 SoC 架构（10 金属层）：<br>• `Ariane`（646×646 GCell, **10.6万线网**）<br>• `NVDLA`（386×386, **13.6万线网**）<br>• `Mempool`（1120×1120, **15.8万线网**，含 Tile/Group/Cluster）<br>• `BSG_CHIP`（1384×1384, **76.8万线网**） | **双轨完整提供**：标准 `.lef/.def/.lib/.sdc` + 简化 `.cap/.net`；改良 **Nangate 45nm** | **直接接 OpenROAD 提取寄生 RC 并跑真实 STA（WNS/TNS）+ 功耗 + 溢出！** 彻底克服 2024 只看线长的毛病；`AlphaRoute` 已开始在此集评测 |
| **`ISPD 2026`**<br>布局后 Buffering & Multi-VT Sizing（UCSD + 复旦 + POSTECH） | [ABKGroup/ISPD26-Contest](https://github.com/ABKGroup/ISPD26-Contest)<br>数据直链：[vlsicad.ucsd.edu/ISPD26-Contest/ispd26.html](https://vlsicad.ucsd.edu/ISPD26-Contest/ispd26.html) | **8 公开 + 4 隐藏（现已全部放开 tar.gz 下载！）**，规模 **1.5万–140万实例**：<br>• 公开：`aes_cipher_top(_v2)`、`jpeg_encoder(_v2)`、`ariane(_v2)`、`bsg_chip(_v2)`（`_v2` 带软布局阻挡）<br>• 隐藏：`ariane_h1 / h2`、`bsg_chip_h1 / h2` | **ASAP7 7.5T Multi-VT (7nm)** + OpenROAD 完整输入 + Docker + 官方 `eval.sh` + 等价检查脚本 | **2026 年最硬核的开源物理设计底座！** 带固定宏、**真实 PDN 供电网阻挡**、全局布线轨道硬上限、逻辑门最大位移惩罚、ERC + WNS/TNS + 动/静功耗联合判分！ |
| **`ICCAD 2022 / 2023`**<br>3D-IC 混合尺寸布局 | [iccad-contest.org](https://www.iccad-contest.org/)；封装见 `Open3DBench` | `case1–4` 工业双层堆叠（Die-to-Die 垂直过孔、带宏/无宏双轨） | 定制 3D 网表格式（`Open3DBench` 已转通 OpenROAD） | 3D-IC 布局算法黄金标准 |
| **`ICCAD 2024 Prob C`**<br>ML/GPU 可扩展门尺寸调整（ASU + NVIDIA） | `iccad-contest.org` / `ASU-VDA-Lab` / `NVlabs/CircuitOps` | OpenROAD 开源设计转 `CircuitOps` 属性图 | **OpenROAD Python API + ASAP7 / Nangate45** | 推动 GPU 加速 + ML 门尺寸调整 |
| **`ICCAD 2025 Prob C`**<br>超越详细布局的增量综合物理优化（NVIDIA） | `iccad-contest.org`（NVIDIA Research 出题） | 工业级已合法化布局，要求同步执行 **Sizing + Buffering + 合法位移（Cell Relocation）** | DEF + 可重放 ECO 变更表（Docker 2h 限时） | 高度贴合签核前最终物理收敛，评估 WNS/TNS + 功耗 + 线长 + 位移 |
| **`ICCAD 2026 Prob C`**<br>**The FloorSet Challenge**（Intel Labs） | [IntelLabs/FloorSet](https://github.com/IntelLabs/FloorSet)<br>HF: `IntelLabs/FloorSet`<br>[arXiv:2405.05480](https://arxiv.org/abs/2405.05480) | **100 万训练样本 + 100 验证 + 100 隐藏测试**；每题 21–120 个不规则矩形/L形 SoC 模块（`FloorSet-Prime` / `Lite`） | PyTorch Tensor + 官方 `iccad2026_evaluate.py` + B*-tree SA 基线 | **全球最大真实 SoC 约束布图集**：含硬边界、预摆放固定块、边亲和力、成组约束；局限是不含后续标准单元详细布线 |

---

### 谱系 3：全开源 RTL-to-GDS 真实芯片设计库（唯一支持“从 Verilog 到真实 GDS 签核”的底座）

如果你的 Benchmark 要测**真实物理 PPA（主频 Fmax、总功耗 Power、核心面积 Area、0 DRC、0 Hold）**，数据源几乎必然来自以下 5 套底座之一：

#### 1. `OpenROAD-flow-scripts (ORFS)` 官方内置库（我们本机 `openroad/orfs:latest` 镜像已实测验证！）
刚刚直接检查了本机镜像 `/OpenROAD-flow-scripts/flow/designs/`，**开箱即用共 67+ 个“设计 × 工艺”组合**，覆盖 **6 套开源工艺库**：
* **`nangate45`（19 个设计）**：`gcd`, `aes`, `ibex`, `jpeg`, `picorv32`, `tinyRocket`, `swerv`, `swerv_wrapper`, `cva6`, `ariane133`, `ariane136`, `black_parrot`, `bp_fe_top`, `bp_be_top`, `bp_multi_top`, `bp_quad`, `mempool_group`, `dynamic_node`, `tpu`。
* **`asap7`（22 个设计，7nm FinFET 现代严苛 DRC！）**：`gcd`, `gcd-ccs`, `aes`, `aes-block`, `aes-mbff`, `aes_lvt`, `ibex`, `jpeg`, `jpeg_lvt`, `ethmac`, `ethmac_lvt`, `picorv32`, `riscv32i`, `riscv32i-mock-sram`, `tinyRocket`, `swerv_wrapper`, `cva6`, `coralnpu`, `tpu`, `mock-alu`, `chi_async_bridge`, `tage_update`, `uart`。
* **`sky130hd`（7 个，真流片工艺）**：`aes`, `chameleon`, `gcd`, `ibex`, `jpeg`, `microwatt`, `riscv32i`（另有 `sky130hs` 5 个）。
* **`gf180`（7 个，格芯真流片）**：`aes`, `aes-hybrid`, `gcd`, `ibex`, `jpeg`, `riscv32i`, `uart-blocks`。
* **`ihp-sg13g2`（7 个，欧洲真流片 BiCMOS）**：`aes`, `gcd`, `i2c-gpio-expander`, `ibex`, `jpeg`, `riscv32i`, `spi`。

#### 2. `ChiPBench`（中科大 MIRA Lab, NeurIPS 2024 D&B · [GitHub](https://github.com/MIRALab-USTC/ChiPBench) · Docker `tuzj/chipbench:v1.0`）
专为解决“RL 布局器只刷 HPWL 不看真实 PPA”而建，把 **20 个完整开源 RTL 设计**在 OpenROAD `Nangate45` 上做成标准化端到端评测集（**2.6万–42.7万单元，10–136 个硬宏**）：
* **RISC-V / CPU 核（14 个）**：`ariane133`（168K cells / 132 macros）、`ariane136`（171K / 136）、`ariane81`（154K / 81）、`bp`（307K / 24）、`bp68`（164K / 68）、`bp_fe` / `bp_fe38`、`bp_be` / `bp_be12`、`bp_multi` / `bp_multi57`、`swerv_wrapper`（98K / 28）/`swerv_wrapper43`（95K / 43）、`or1200`（27K / 36）、`mor1kx`（68K / 78）。
* **GPU / NPU / 外设（6 个）**：`isa_npu`（**427K cells / 548K nets / 15 macros**）、`VeriGPU`（71K / 12）、`vga_lcd`（127K / 62）、`dft68`（42K / 68）、`ethernet`（35K / 64）。
* **价值与局限**：极干净的端到端含宏基线，但仅限 `Nangate45` 一种较宽松的学术工艺（缺少 `ASAP7` 7nm 严苛 DRC 和 PDN 阻挡压力）。

#### 3. `UCSD MacroPlacement`（[TILOS-AI-Institute/MacroPlacement](https://github.com/TILOS-AI-Institute/MacroPlacement) · IEEE TCAD 2026）
UCSD Andrew Kahng 组为公开透明复现 Google `AlphaChip / Circuit Training` 而建，同时提供 **Nangate45 与 ASAP7 缩放 7nm** 的 `ariane133/136`、`black_parrot`、`bp_quad`、`swerv_wrapper`、`mempool_macro` 等全套脚本与 `CT-AC-DP`（2026.01 最新更新）基准数据。

#### 4. `RosettaStone 2.0`（UCSD ABKGroup, ISPD 2026 · [arXiv:2601.17520](https://arxiv.org/abs/2601.17520)）
基于 `OpenROAD-Research` / `ORFS-Research`，统一封装 **2D 平面 + Pin-3D 混合键合 3D** 的完整 RTL-to-GDS 参考流，采用 `METRICS2.1` 标准化 JSON 指标与 CI 回归榜单，是当前学术界复现物理设计最规范的参考基准框架。

#### 5. `Open3DBench v1.1`（南大 LAMDA / 北大 · [GitHub](https://github.com/lamda-bbo/Open3DBench) · [arXiv:2503.12946](https://arxiv.org/abs/2503.12946)）
取自 ORFS 的 **13 个开源 RTL 设计**，映射到双层堆叠工艺 **`NanGate45_3D`**（复制金属层模拟 F2F 双层布线），分 8 个含宏设计（支持 MoL / ICCAD'23 LoL，含 `ariane133/136`、`black_parrot` 等）与 5 个无宏设计（ICCAD'22 LoL），支持完整 3D PPA + 热仿真评测。

---

### 谱系 4：大规模 ML-for-EDA 预采集物理特征 / 图 / 版图库（训练代理模型、GNN、VLM 必备）

| 数据集 | 时间 / 机构 | 规模与数据来源 | 工艺与工具链 | 提供的模态 / 标签 | 适合做什么？ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[CircuitNet 1.0 / 2.0 / 3.0](https://github.com/circuitnet/CircuitNet)** | 2022 – **2026.05 (v3.0)**（北大/北邮/上交等） | **>20,000 个版图样本**；源电路含 `RISCY`、`ZERO-RISCY`、`RISCY-FPU`、`NVDLA-small/large`、`OpenC910`、`Vortex GPU` | v1.0 商业 28nm；v2.0 商业 14nm FinFET；**v3.0 (2026.05) 开源 N45 PDK** | 拥塞图、DRC 热点图、IR Drop 图、时序/功耗报告、LEF/DEF 与图结构 | 拥塞/DRC/IR Drop/时序快速代理模型训练（解决 P&R 闭环反馈慢的问题） |
| **[CircuitOps](https://github.com/NVlabs/CircuitOps)** | NVIDIA Research | OpenROAD 设计网表转统一**带标签属性图（LPG）+ 关系表** | OpenROAD + `Nangate45 / ASAP7` | 单元/引脚/线网/时序全属性表 + gRPC 推理接口 | 支撑 ICCAD'24 Sizing 赛题，适合图学习 + LLM 工具结构化读网表 |
| **[ForgeEDA](https://arxiv.org/abs/2505.02016)** | 2025.05 | **1,189 个真实开源硬件仓库**（6 大类 20 子类） | `SkyWater 130nm` + 商业 Cadence Innovus | RTL + 映射后网表 + AIG + 布局后网表 + 子图数据集 | 跨阶段（RTL→物理）多模态对齐与早期 PPA 预测 |
| **[R2G](https://arxiv.org/abs/2604.08810)** | 2026.04 | **30 个开源 IP 核**（单图最高达 $10^6$ 节点/边） | OpenROAD DEF-to-Graph 五阶段管线 | 5 种严格“信息对等”的阶段电路图视图（综合/布局/布线） | 专门解耦“图表示选择 vs GNN 模型选择”对拥塞与线长预测的影响 |
| **[FloorSet](https://github.com/IntelLabs/FloorSet)** | Intel Labs (`2405.05480` + ICCAD'26) | **100 万训练 + 200 测试**不规则 SoC 布图（21–120 块） | 合成+真实工业 SoC 约束分布 | 多边形轮廓、预摆放固定块、面积/长宽比/边亲和约束 | 数据驱动 SoC 布图模型预训练与 ICCAD'26 刷榜 |
| **[R-Zoo](https://ieeexplore.ieee.org/)** | 上交 iCAS Lab（IEEE Data Descriptions 2026） | **数千个经校验的不规则（Rectilinear）布图基准** | 物理设计多边形布图规范 | 经合法性验证的多边形布图集合 | 弥补传统全矩形布图集脱离真实 L 形/T 形 SoC 芯片的缺陷 |

---

### 谱系 5：2025–2026 专项 LLM/VLM Agent P&R 评测集“题源大起底”

这一步最关键：**拆穿各个 2026 新 Bench 背后到底用了哪些电路，看看谁和谁在“复用同一批老电路”！**

| 2026 Agent Bench | 真实底层题源（扒开看本质） | 规模与工艺 | 客观评估与我们如何避重 |
| :--- | :--- | :--- | :--- |
| **`PostEDA-Bench`** (`2605.06936`) | 从 `RTLLM v2`(50) + `VerilogEval`(156) + `OpenCores`(1,283) 跑 `ASAP7` 筛出 `>300 门` 非重复设计，网格扫描帕累托前沿后人工劣化 | **145 题**（70 DRC + 75 PPA），`ASAP7` OpenROAD | **电路偏中小（多在数百到几千门，无百宏级大核）**；外层调参/单目标已偏简，仅多目标 PPA(20%) 和多步 DRC(2–25%) 难 |
| **`PDAgent-Bench`** (`2606.17253`) | 商业 28nm 工业产物问答/脚本 + 宏摆放子集直接复用 **`ChiPBench` 的 5 个电路** | 353 题（商业 28nm + OpenROAD） | 综合体检型，但商业 28nm 部分社区无法零门槛复现 |
| **`PlaceReasoner-Bench`** (`2609.21263`) | 8 个开源含宏 RTL 设计 × 2 种长宽比（1:1 / 2:1，60% 利用率） | **16 题**，100% OpenROAD | 纯宏坐标摆放，不含标准单元布局/布线算法修改 |
| **`OpenLayout-Bench`** (`2611.18517`) | 原子题蒸馏自 ISSCC/VLSI/CICC 流片脚本；全流题为 10 个开源核（`TinyRISCV / Open910 / NVDLA-small & large / AES-256 / ETHMAC` 等） | 原子题 + 10 核商业流（Innovus/ICC2 28nm） | 强绑定商业工具，开源社区难复现 |
| **`DAC26_DRC_Benchmark`** & **`AgentDRC`** | 开源模块跑 OpenROAD `ASAP7` 后收集真实无法自动清零的残余 DRV（68–765 个违例） | 7+ 模块 / L1+L2 违例，`ASAP7` + KLayout | 只改布线后 GDS 多边形，不触碰布局/布线引擎本体 |
| **`WaveletECO`** (`2609.23444`) | **22 个设计严格切分 13 Seen + 9 Unseen**，共 594 次闭环物理 ECO 运行（面积增幅硬限 <1%） | 22 设计，物理 ECO | **`Seen / Unseen` 泛化切分极值得借鉴！** |
| **`Industrial Floorplan`** (`2611.12048`) | 1 个闭源真实工业大芯片（99 块硬宏，71% 面积占满 L 形版图） | 1 实例，商业流 | 极强实证案例，但无法开源给社区复现 |

---

### 谱系 6：溯源到底——全球所有开源 P&R 基准背后的“真正老祖宗”

扒完 30+ 数据集你会发现，整个学术界能合法开源跑全流程的真实芯片电路，追根溯源其实都来自 **5 套开源工艺库（PDK）** 和 **7 大上游开源硬件社区**：

1. **5 套开源 PDK 工艺库（决定规则严苛度与仿真速度）**：
   * **`Nangate45`（FreePDK45，45nm，10 金属层）**：学术界最通用、OpenROAD/ChiPBench/ISPD'25 标配；优点是快、兼容性最好，缺点是虚拟教学工艺、规则较宽松。
   * **`ASAP7`（ASU+Arm，7nm FinFET 预测工艺，7.5T Multi-VT）**：**2025–2026 最受顶会青睐！** 规则极其贴近现代先进节点（极易出复杂真实 DRC，支持多阈值功耗优化），是 `ISPD 2026`、`PostEDA-Bench`、`DAC26_DRC`、`AgentDRC`、`AuDoPEDA` 的核心工艺。
   * **`SkyWater 130nm`（`sky130hd/hs`，5 金属层）**：Google/Efabless 真实流片工艺（`ForgeEDA`、`CLOSER-Bench`、`Tiny Tapeout`），优点是能真流片，缺点是金属层少、大设计极易布线堵死。
   * **`GF180MCU`（格芯 180nm）** & **`IHP SG13G2`（130nm BiCMOS）**：近年新增的真实流片开源 PDK，适合做**跨工艺泛化（Cross-PDK Generalization）**测试。
2. **7 大上游真实开源 RTL 源头（可用来持续扩充防污染新设计）**：
   * **OpenHW Group / ETH PULP**：`Ibex`、`CVA6 / Ariane`、`RISCY`、`MemPool`（Tile / Group / Cluster）；
   * **University of Washington BSG**：`BlackParrot`（FE/BE/Multi/Quad）、`BSG_CHIP`（百万门级）；
   * **UC Berkeley Chipyard**：`Rocket-Chip`、`BOOM` / `MegaBOOM`、`Gemmini` 脉动阵列；
   * **CHIPS Alliance / Western Digital**：`SweRV EH1 / EH2 / EL2`、`Caliptra`；
   * **NVIDIA / Google Open Accelerators**：`NVDLA`（small/large）、`Coral NPU`、`Vortex GPU`；
   * **阿里平头哥 OpenT-Head / 中科院香山**：`OpenE902 / E906 / C906 / C910`、`XiangShan`；
   * **OpenCores / Tiny Tapeout / lowRISC OpenTitan**：`AES`、`JPEG`、`ETHMAC`、`VGA_LCD`、`OR1200`、`MOR1KX`、`OpenTitan` 及数百个按流片批次更新的小芯片。

---

## 三、面向自建 P&R Benchmark 的“数据集选型避坑与黄金切分方案”

摸透全部工作与数据源后，如果我们拍板做 **`P&R-AlgoBench`（改 OpenROAD / DREAMPlace 底层 C++/CUDA 源码）** 或 **高密度原生可布线性收敛基准**，最关键的设计原则是：**绝不闭门造玩具电路，而是站在 2025–2026 最新工业底座的肩膀上，构造严格的 `Seen 开发 → Unseen 大电路 / 跨工艺` 泛化裁判！**

### 建议的 4 引擎 × Seen/Unseen 黄金数据矩阵（100% 开源可合法分发）

| 靶标 P&R 子引擎（可修改源码） | Seen 开发集（快迭代：30–90 秒/次） | Unseen 隐藏验收集（防过拟合 + 工业规模） | 跨工艺泛化校验 | 核心裁判指标（Judge 独立编译重跑） |
| :--- | :--- | :--- | :--- | :--- |
| **1. 全局/详细布局**<br>OpenROAD `src/gpl` (`RePlAce`) & `src/dpo` + `DREAMPlace` | `ORFS/nangate45`: `aes`, `ibex`, `jpeg`, `swerv_wrapper` | `ChiPBench` 隐藏含宏大核（`ariane133`, `bp`, `isa_npu` 427K, `VeriGPU`）+ `ISPD 2015` LEF/DEF | `Nangate45 → ASAP7`（`ethmac`, `cva6`, `coralnpu`） | 经默认下游 CTS+布线后的 **真实 rWL、WNS/TNS、0 DRC、运行时间**（拒绝只看 HPWL！） |
| **2. 布局后缓冲 & Sizing**<br>OpenROAD `src/rsz` (`Resizer`) | **`ISPD 2026` 公开 4 题基础版**：`aes_cipher_top`, `jpeg_encoder`, `ariane`, `bsg_chip` | **`ISPD 2026` 带阻挡 `_v2` + 4 隐藏大题**（`ariane_h1/h2`, `bsg_chip_h1/h2`，至 **140 万实例 + PDN 阻挡**） | `ASAP7 7.5T Multi-VT → Nangate45 / Sky130HD` | 直接复用官方 `ISPD 2026 eval.sh` + 等价检查：**WNS/TNS + 总功耗 + ERC + 位移 + 全局布线溢出** |
| **3. 全局布线（GR）**<br>OpenROAD `src/grt` (`FastRoute 4.1`) / `CUGR 2.0` | `ORFS` 中小设计 + `ICCAD 2019` 子集 | **`ISPD 2025` 真实工业 SoC**（`Ariane`, `NVDLA`, `Mempool`, `BSG_CHIP` 76.8万线网） | `Nangate45 → ASAP7` | **OpenROAD 真实寄生提取后 WNS/TNS + 功耗 + 溢出 + 下游 `TritonRoute` 线长/过孔** |
| **4. 详细布线（DR · 🔥 0 人触碰真空白）**<br>OpenROAD `src/drt` (`TritonRoute`) | `ISPD 2018` 子集（`test1–4`）+ 高利用率压力 `ORFS`（Util 70–80%） | **`ISPD 2018` (`test8–10`) + `ISPD 2019` (`test1–10`, 至 90 万单元)** + `ASAP7` 高密度残余 DRV 压力集 | `45nm/32nm ISPD → ASAP7 7nm` | **残余 DRV 数量（硬门槛/削减率）+ 详细布线耗时（提速比）+ 真实线长与过孔数** |

> **关键防坑提醒**：
> 1. **切忌把 `ISPD 2005` Bookshelf 当主裁判**：它可以作为 `DREAMPlace` 模块的轻量辅助测试，但顶会审稿人（DAC/ICCAD/NeurIPS）现在普遍要求 **LEF/DEF + 下游真实布线/STA 签核**（`ChiPBench`、`PlaceReasoner`、`ISPD 2025/2026` 均已确立此共识）。
> 2. **切忌像 `PostEDA-Bench` 一样只用 300–2,000 门的小电路**：一定要包含 `10万–140万` 实例的真实含宏/带 PDN 阻挡设计（`ChiPBench`、`ISPD 2025/2026`、`ISPD 2019` 均已现成开源，零造题成本）。
> 3. **把 `CircuitNet 3.0 (2026.05 N45)` / `ForgeEDA` / `R2G` 留作 Method 侧弹药**：如果要和刘嘉顺一起做第二篇方法论文（比如 RL 后训练或快速代理模型引导源码进化），这些预采集库可以直接用来训代理模型或做冷启动微调。
