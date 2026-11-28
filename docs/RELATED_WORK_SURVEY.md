# 芯片设计 AI Benchmark 行业全景深度调研（2023–2026）

> **调研目的**：为构建 `ChipRSI-Bench` 并冲击顶会学术论文（NeurIPS / ICLR / DAC / ICCAD / ASPLOS）梳理清晰的 Related Work 脉络，按芯片设计环节分为 **6 大类别**，重点剖析 **英伟达（NVIDIA）系列标杆基准** 的质量与局限，汇总当前前沿模型（GPT / Claude / Llama / 专用 Agent）的真实表现边界，明确我们的核心 Research Gap 与学术立意。

---

## 一、宏观演进趋势：从“单文件写语法”到“物理闭环 PPA”

过去三年，芯片设计领域的 AI Benchmark 经历了三次标志性代际跃迁：
1. **第一代（2023–2024，前端单模块代码生成）**：以 `VerilogEval`、`RTLLM` 为代表，测“给一段描述能不能写出通过仿真的短 Verilog”。如今已被前沿模型打穿（>95%），基本饱和。
2. **第二代（2025，复杂多文件、验证与早期 PPA）**：以 NVIDIA `CVDP`、`ChipBench`、`RealBench`、`AssertLLM2`、`RTL-OPT` 为代表，引入层次化 CPU IP、测试平台/形式化断言、Bug 调试与综合后 PPA。前沿模型得分断崖式跌至 **20%–40%**。
3. **第三代（2026，长程 Agentic 物理实现与 RTL-to-GDS 闭环）**：以 NVIDIA & ChipAgents `Build-A-Chip-Bench`、`FluxBench`、`SILICA-Bench` 为代表，正式跨过“功能仿真墙”，进入综合 $\rightarrow$ 布局布线 $\rightarrow$ 时钟树 $\rightarrow$ 签核 GDSII 的真实物理世界。前沿大模型在此遭遇严峻的**“逻辑与物理鸿沟（Logic-vs-Physics Gap）”**——端到端综合得分仅 **8%–17%**，且极少能在真实物理流程上稳定取得 >5% 的 PPA 增益。

---

## 二、重点深挖：英伟达（NVIDIA）下场打造的三大标杆 Benchmark 质量评测

英伟达是全球在 AI4EDA 评测领域投入最系统、话语权最强的厂商，先后推出了三代层层递进的标杆：

### 1. `VerilogEval` (v1 ICCAD'23 / v2 2024, NVIDIA Research)
- **在做什么**：156 道源自 HDLBits 的单模块 Verilog 补全与 Spec-to-RTL 题目，通过仿真（iverilog/Verilator）测功能正确率。
- **质量评价**：⭐⭐⭐⭐（开山奠基作，规范了硬件代码评测流程，开源极好）
- **现有模型水平**：**已彻底饱和**——前沿模型搭配基础迭代 Agent 通过率已达 **94%–97%**，如今只适合做弱模型/小模型的入门冒烟测试。

### 2. `CVDP` — Comprehensive Verilog Design Problems (arXiv:2506.14074, NVIDIA Research & Turing, 2025)
- **在做什么**：包含 **783 道真实工业级上下文题目**，横跨 **13 大类任务**（代码补全、Spec-to-RTL、代码修改、多模块 IP 复用 `cid05`、Lint/QoR 改进 `cid07`、Testbench 激励与检查器 `cid12/13`、SVA 形式化断言 `cid14`、Bug 调试 `cid16`），且首次将题目明确拆分为 **Non-Agentic（单轮）** 与 **Agentic（多轮工具交互）**。
- **质量评价**：⭐⭐⭐⭐⭐（**目前前端综合质量最高的开源 Bench**，题目贴近真实生产代码库，验证类题目极有挑战）
- **现有模型水平**：
  - 原论文评测（pass@1, $n=5$）：**Claude 3.7 Sonnet ~34%**，**GPT-4.1 ~29%**，**Llama 3.1 405B ~23%**，**Llama 3.1 70B ~18%**；
  - **关键发现 1（Agentic 反而掉分）**：切到需要多轮交互/模块复用的 Agentic 子集时，GPT-4.1 暴跌 8 个百分点至 **21%**，Claude 3.7 跌 4 个百分点；
  - **关键发现 2（验证远难于生成）**：Testbench 检查器、断言生成类任务通过率常跌至**个位数到十几%**。
- **核心局限**：**完全停留在前端 RTL 与仿真阶段**，没有任何布局布线（P&R）、时序收敛或真实物理版图 PPA 评估。

### 3. `Build-A-Chip-Bench` (ChipAgents & NVIDIA, Oct 2026) —— 最新全流程标杆
- **在做什么**：跨越 **12 个完整数字芯片设计环节**（Workload Spec $\rightarrow$ 架构 $\rightarrow$ 微架构 $\rightarrow$ RTL $\rightarrow$ 验证 $\rightarrow$ 综合 $\rightarrow$ Floorplan $\rightarrow$ 布局 $\rightarrow$ CTS $\rightarrow$ 布线 $\rightarrow$ 时序/功耗签核 $\rightarrow$ DRC/LVS 物理验证出 GDS），底层采用 **OpenROAD + 开源 Nangate45 PDK**！典型大题如：在 Nangate45 上给 `Qwen3-0.6B (INT4)` 从 0 设计定制推理加速器（硬指标：400 MHz、面积 $<6\text{ mm}^2$、功耗 $<10\text{ W}$、达标吞吐率）。
- **评测机制**：严苛的**二元硬门禁**（隐藏 Verification IP 功能测试 + 可布线 + 0 Hold 违例 + 0 DRC）——任一项不过直接判 **0 分**；过门禁后再按相对约束的 **PPA** 打分。
- **现有模型水平**（首期官方榜单）：
  - **Claude Fable 5.1**：总榜第一，综合分仅 **16.6%**；
  - **GPT-6 Astra**：逻辑仿真通过率不错，但全流程综合分仅 **8.7%**；
  - **核心规律**：前沿模型大约有 ~40%–65% 的任务能过功能仿真，但一旦进入物理实现（综合/布线/DRC/Hold），最终能产出合法可流片版图的骤降至 **10%–16%**。
- **客观质量审计（优点 & 留给我们的学术空白）**：
  - **极高价值**：① 行业顶级背书，直接证明 **OpenROAD + Nangate45** 是国际顶会/工业界认可的权威开源评测底座；② 确立了“硬门禁 + 相对 PPA”的科学评测范式；③ 暴露了 AI 跨阶段回溯修正（物理失败反推改 RTL）的致命短板。
  - **三大短板（我们的 Paper 突破口！）**：
    1. **开放复现度受限**：首期偏重机构滚动榜单（rolling leaderboard），并非从第一天就全量开源题库与可自由插拔的 RL/Agent 沙箱；
    2. **“零分断层（Zero-Score Cliff）”严重**：12 步全捆绑导致最强模型才 16.6%、其他模型接近 0 分，**无法精细解耦归因**（到底死在架构设计、RTL 编码，还是后端物理调优与时序收敛？）；
    3. **缺乏单阶段深度物理压榨与非 LLM 参照系**：未能系统评估“给定确定 RTL 时，大模型 Agent 做多轮后端物理迭代（RSI）到底能不能打赢传统黑盒优化算法（贝叶斯优化/RL）”。

---

## 三、按芯片设计环节的六大类别全景分类调研

### 类别 1：前端 RTL 代码生成（Frontend RTL Generation）
> **在做什么**：根据自然语言规格书、接口定义或代码上下文，生成功能正确的 Verilog / SystemVerilog 代码。

| Benchmark | 机构 & 年份 | 题量与特点 | 质量评级 | 现有 SOTA 模型水平 | 主要局限 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **VerilogEval v1/v2** | NVIDIA (2023–24) | 156 题 HDLBits 单模块 | ⭐⭐⭐⭐ | 94%–97%（已饱和） | 扁平单文件，无层次与 PPA |
| **RTLLM v1.1/v2.0** | 学术界 (DAC'24) | 50 题算术/存储/控制模块，附初步综合 PPA | ⭐⭐⭐☆ | ~55%–84% | 规模偏小，综合流较简单 |
| **RTL-Repo** | 学术界 (2024) | 多文件仓库级 RTL 代码补全 | ⭐⭐⭐☆ | 中等 | 偏补全而非完整工程闭环 |
| **CVDP** | NVIDIA & Turing (2025) | **783 题 × 13 大类**，含 Non-Agentic & Agentic | ⭐⭐⭐⭐⭐ | Claude 3.7 ~34% / GPT-4.1 ~29% | 仅限前端，无 P&R 与真实物理 PPA |
| **ChipBench** | 学术界 (2025–26) | 层次化 CPU IP、Debug、多语言参考模型 | ⭐⭐⭐⭐☆ | 整体 ~37%，CPU IP <22%，深层嵌套近 0% | 揭示“层次化悬崖”，但无物理后端 |
| **RealBench** | 学术界 (2025–26) | 工业级超长 Spec IP + 行覆盖率 + 形式化检查 | ⭐⭐⭐⭐ | 个位数至低两位数 | 仅限前端功能正确性 |

---

### 类别 2：硬件验证、调试与形式化检查（Verification, Debug & Formal）
> **在做什么**：自动生成 Testbench 测试激励、SystemVerilog 断言（SVA）、定位并修复 RTL 逻辑 Bug、形式化属性证明。

| Benchmark | 机构 & 年份 | 题量与特点 | 质量评级 | 现有 SOTA 模型水平 | 主要局限 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **CVDP (Verif 子集)** | NVIDIA (2025) | `cid12/13/14/16` 测试平台、断言与 Debug | ⭐⭐⭐⭐⭐ | 多项验证任务跌至个位数~十几% | 未与后端物理错误结合 |
| **AssertLLM / AssertLLM2** | 港科大/学术界 (2024–26) | 83 个真实设计，从 Spec/波形生成 SVA + 变异注错捕虫 | ⭐⭐⭐⭐ | 多 Agent 管线大幅领先零样本 GPT-4o | 依赖商业形式化工具（如 JasperGold） |
| **FVEval** | 学术界 (2025) | 自然语言 $\rightarrow$ SVA 与直接 RTL 形式化属性推理 | ⭐⭐⭐☆ | 直接提示极低；迭代 ProofLoop 可翻倍（约 ~21% pass@10） | 题目规模偏小，商业工具门槛高 |
| **VeriDebug** | 港城大等 (2025) | 统一 Bug 定位、错误分类与代码修复 | ⭐⭐⭐⭐ | 定位 Acc@1 达 67.2%，修复 64.7%（远超零样本） | 聚焦语法/功能 Bug，不涉时序/拥塞 Bug |
| **GateTruth** | 学术界 (2026) | 审计 LLM 硬件评测用 Testbench 的严谨度（变异测试） | ⭐⭐⭐⭐ | 揭露大量既有前端 Bench 单测存在漏检漏洞 | 属于元评测工具（可借鉴到我们 Track B/C） |

---

### 类别 3：逻辑综合与前端 RTL 级 PPA 优化（Synthesis & RTL-Level PPA Opt）
> **在做什么**：给定“功能正确但微架构粗糙”的 RTL，要求 AI 重构代码（流水线、位宽优化、资源复用、状态机重编码）以降低综合后面积/功耗或提升频率。

| Benchmark | 机构 & 年份 | 题量与特点 | 质量评级 | 现有 SOTA 模型水平 | 主要局限 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **RTL-OPT** | **港科大 HKUST** (arXiv:2601.01765, 2026) | **36 对手工构造**“劣化 RTL vs 人类专家 Golden RTL”（组合/流水线/FSM/存储），用 **Synopsys DC + 形式化等价检查 (CEC)** 评测 | ⭐⭐⭐⭐⭐ | 通用 LLM 裸跑极难达到专家上限，易引发时序恶化；需配合类似 **Dr. RTL** 的闭环技能学习 Agent | ① 只做到逻辑综合，**未跑 P&R 物理布局布线**；② 强绑定闭源 Synopsys DC，社区难复现 |
| **Dr. RTL** | 港科大等 (2026) | 面向闭环 RTL 时序优化的 Agent 与自进化评测范式 | ⭐⭐⭐⭐ | 显著超越零样本模型 | 偏重单点时序优化与商业综合工具 |

---

### 类别 4：后端物理实现、布局布线与 EDA 脚本/DSE（Backend P&R & EDA Automation）
> **在做什么**：这是我们 **Track A 的直接战场**！涵盖宏单元布局（Macro Placement）、后端 EDA 流程脚本生成、物理设计 QA、以及布局布线参数与空间探索（DSE）。

| Benchmark | 机构 & 年份 | 题量与特点 | 质量评级 | 现有 SOTA 模型水平 | 主要局限（为什么仍存在巨大空白！） |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **ChiPBench** | 北大/华为等 (**NeurIPS 2024**) | **20 个真实电路**（CPU/GPU/NPU，含宏单元），用 **OpenROAD 完整 P&R 跑出最终真实 PPA**，打破“HPWL 代理指标好 ≠ 真实 PPA 好”的幻觉 | ⭐⭐⭐⭐⭐ | 评测 MaskPlace / AutoDMP / ChiPFormer 等**专用 RL 宏布局算法**，发现多数算法在真实 PPA 上反而不如传统解析法 | **不测 LLM / Coding Agent**，仅聚焦宏单元坐标摆放算法 |
| **CircuitNet (1.0–3.0)** | 北大等 (2022–26) | 超大规模多模态物理设计数据集（拥塞、IR Drop、DRC 预测） | ⭐⭐⭐⭐⭐ | 扩散/多模态模型 IR Drop Pearson 达 0.95、SSIM 0.78 | 属于**物理预测数据集**，不是 Agent 交互优化评测 |
| **EDA-Corpus / ORD-QA** | 学术界 (2024) | 1,000–1,500 条 OpenROAD 文档 QA 与“自然语言 $\rightarrow$ Tcl/Python 脚本”配对 | ⭐⭐⭐☆ | 测脚本语法与问答正确率 | **只测写单段脚本/答题，不测闭环迭代卷真实 PPA** |
| **ChatEDA / ChatEDA-Bench** | 港中文等 (2023–25) | 任务规划 + EDA 脚本生成与执行评估（AutoMage） | ⭐⭐⭐⭐ | 微调控制器 AutoMage 显著强于通用模型 | 侧重“能否调通流程”，而非“极限压榨多目标 PPA 上限” |
| **MCP4EDA** | 学术界 (2025–26) | 用 MCP 连接 Claude/Cursor 与 OpenROAD/OpenLane 做后端感知优化 | ⭐⭐⭐☆ | 验证了闭环反馈对 PPA 的有效性 | 偏向 Agent 框架演示，缺乏大规模防作弊标准化榜单 |
| **ISPD / ICCAD Contests** | 国际 EDA 竞赛 (历年) | 工业界标准布局/布线/时序算法竞赛题库 | ⭐⭐⭐⭐⭐ | 传统 C++/GPU 求解器（如 DREAMPlace） | 传统算法竞赛格式，无 LLM Agent 沙箱与多目标综合评判 |

> **关键发现（Category 4 黄金空白！）**：  
> 学术界目前有测“**专用 RL 算法宏摆放**”的 `ChiPBench`，有测“**写 OpenROAD 脚本/问答**”的 `EDA-Corpus / ChatEDA`，**但几乎没有一个完全开源、高并发、强防作弊、跨多工艺节点（130nm/45nm/7nm）与多商业权重画像、专门评估 Coding Agent（Codex / Claude Code）做多轮物理 PPA 迭代（对标 DSO.ai）并横向对比传统贝叶斯优化算法的标准化 Benchmark！**

---

### 类别 5：端到端全流程自主芯片设计（End-to-End Agentic RTL-to-GDS）
> **在做什么**：长程 Agent 接管多阶段工具链，直接输出签核级物理版图与真实 PPA。

| Benchmark | 机构 & 年份 | 题量与特点 | 质量评级 | 现有 SOTA 模型水平 | 核心发现与局限 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Build-A-Chip-Bench** | **ChipAgents & NVIDIA** (Oct 2026) | 12 步全流程 Spec $\rightarrow$ OpenROAD (Nangate45) $\rightarrow$ GDS；硬门禁 + PPA | ⭐⭐⭐⭐⭐ | Claude Fable 5.1 **16.6%**，GPT-6 Astra **8.7%** | 行业最高标杆；但半封闭滚动榜且 12 步捆绑导致严重零分断层，难做细粒度诊断 |
| **FluxBench / FluxEDA** | 学术界 (arXiv:2607.17528, Jul 2026) | PicoRV32（55nm 商业工具 350/700 MHz），提出 **Token ROI** 与阶段完成度指标 | ⭐⭐⭐⭐☆ | 专用状态化 Agent FluxEDA 得分 96–98（100% 完成），比通用 Claude Code + EDA Skills 高 **8.39×**（CC 仅 2/8–3/8 完成 ECO，31.7% 死于 Tcl 报错） | **案例极其单一**（仅 PicoRV32 两个频点），且依赖闭源商业 EDA + 55nm 商业库，无法开源复现 |
| **SILICA-Bench** | 学术界 (ICLR 2027 sub #56808, 2026) | **36 个跨 8 领域设计**，测长程 Agent 的经验证 RTL-to-GDS 物理 PPA 改进；提出 **Protected Post-Route Replay** | ⭐⭐⭐⭐⭐ | 合法率 ≥ 93%，但**无任何 Joint 系统能在超过 1/3 的任务上稳定取得 >5% 真实 PPA 增益**，大量优化实为倒退 | **与我们最接近的顶会工作！** 但依赖商业闭源流程，开源复现门槛高，且未做开源跨工艺与多模态版图诊断 |

---

### 类别 6：模拟电路与综合领域知识问答（Analog / Domain QA，全景补全）
- **`AnalogCoder` / `AnalogCoder-Pro` (2024–2026)**：13–30 类模拟电路拓扑生成与器件尺寸优化（闭环 SPICE 仿真 + 贝叶斯调参），代表模拟电路方向的最高水平。
- **`ChipNeMo` (NVIDIA, 2023–2024)**：英伟达内部芯片领域大模型及三类内部评测（工程助手 QA、EDA Tcl 脚本生成、Bug 总结），开创了领域适配先河，但评测集未公开。

---

## 四、发顶会 Paper 的核心定位矩阵（Research Gap & 我们的卖点）

把 `ChipRSI-Bench` 与最具代表性的 **8 个标杆 Benchmark** 放在同一张表里对比，我们的学术创新点和不可替代性一目了然：

| Benchmark | 阶段覆盖 | 100% 开源可复现 Docker | 真实 P&R 物理 PPA | Agentic 多轮 RSI 评估 | 分层解耦（避免 0 分断层） | 跨多工艺 & 商业权重合成 | 强防作弊隔离重跑 | 多模态版图诊断支持 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **VerilogEval v2** (NVIDIA) | 前端生成 | ✅ | ❌ | ❌ | — | ❌ | ✅ | ❌ |
| **CVDP** (NVIDIA, 2025) | 前端全栈+验证 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ | ❌ |
| **ChipBench** (2025) | 前端 CPU IP+Debug | ✅ | ❌ | 部分 | ✅ | ❌ | ✅ | ❌ |
| **ChiPBench** (NeurIPS'24) | 后端宏摆放(RL) | ✅ | ✅ | ❌(非LLM) | — | ❌ | ✅ | ❌ |
| **RTL-OPT** (HKUST, 2026) | RTL重构+综合 | ❌(Synopsys) | 仅综合 | 部分 | ✅ | ❌ | ✅(CEC) | ❌ |
| **FluxBench** (2026) | RTL-to-GDS | ❌(商业55nm) | ✅ | ✅ | ✅ | ❌(单电路) | ✅ | ❌ |
| **SILICA-Bench** (2026) | RTL-to-GDS优化 | ❌(商业流) | ✅ | ✅ | 部分 | ❌ | ✅ | ❌ |
| **Build-A-Chip** (NVIDIA, 2026) | 端到端12步 | ⚠️(半封闭榜) | ✅ | ✅ | ❌(仅16.6%) | ❌(单工艺) | ✅ | ❌ |
| **ChipRSI-Bench (Ours)** | **分层 Track A→C** | **✅ (ORFS)** | **✅ (全签核)** | **✅ (含收敛曲线)** | **✅ (4阶段梯度)** | **✅ (3工艺×4画像)** | **✅ (6重防作弊)** | **✅ (原生拥塞/时序图)** |

### 论文核心贡献点（Contributions）可以这样立住：
1. **填补开源物理闭环空白**：针对 `RTL-OPT / FluxBench / SILICA-Bench` 绑定闭源商业工具不可复现、`Build-A-Chip-Bench` 端到端严重 0 分断层的双痛点，提出首个**完全开源、零 NDA、Docker 高并发、分层渐进（Track A $\rightarrow$ A+ $\rightarrow$ B $\rightarrow$ C）**的 Agentic 芯片 PPA 优化评测基准。
2. **科学可控的题目合成与防作弊体系**：提出“**IP × 跨工艺（130nm/45nm/7nm）× 多商业权重画像**”的物理目标合成法与 **Headroom 探底质检**，配合 **Protected Post-Route Replay + 6 道硬门禁 + 几何平均 PPA Index**（及 Track B 的 Yosys EQY 数学等价防作弊）。
3. **直击科学本质的深度实证分析**：
   - **LLM Coding Agent（Codex / Claude Code / Gemini）vs. 传统黑盒优化算法（Random Search / 贝叶斯优化 Optuna / RL）** 同预算正面对决：回答“大模型到底是真懂芯片物理因果推理，还是不如传统黑盒调参？”；
   - **纯文本诊断 vs. 多模态版图视觉诊断（看拥塞热力图 & 关键路径图）** 消融实验；
   - **OpenROAD 开源主榜 vs. Synopsys 商业引擎（高校合法集群小规模子集）交叉相关性验证**，用数据证明开源 Bench 的结论可直接外推至真实芯片工业界！
