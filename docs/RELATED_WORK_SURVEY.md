# 芯片设计 AI Benchmark 全景调研报告（2023–2026.12）

> **调研范围**：截至 **2026 年 12 月**，系统梳理覆盖 2023–2026 年 NeurIPS / ICLR / DAC / ICCAD / IJCAI / ACL / EMNLP / MLCAD / ISPD / TODAES / arXiv 的 **9 大类别、60 组基准条目（覆盖 75+ 篇论文与官方发布）**。  
> **每项包含 6 个维度**：数据来源、执行方式、配合软件与工艺、判分方式、最新模型表现、局限与空白。  
> **文档同步**：本文档与交互式网页 `docs/index.html` 的 60 组基准数据保持一致；布局与布线（P&R）全量 50+ 篇工作与 30+ 公开数据集/真实数据源谱系详表见独立专题报告 [`PNR_EXHAUSTIVE_SURVEY.md`](./PNR_EXHAUSTIVE_SURVEY.md)。

---

## 一、2026 年底宏观进展：从前端饱和到后端与系统级瓶颈

1. **第一代（2023–2024，前端单模块 RTL）**：`VerilogEval v1/v2`（92%–97%）、`RTLLM v2` —— 已基本饱和。
2. **第二代（2025–2026 上半年，多文件/仓库级修 Bug/安全/HLS）**：给定 Issue 修复已知 Bug（北大 `HWE-Bench` v1.1 达 92.6%、`CVDP Heavy` 修正测试后达 99%）在 Coding Agent 上已有很高通过率；但真实 CPU 子模块生成（`CPU-Eval` 31.4%）、从零搭建 UVM 验证环境（`DVBench` 21.05%）与隐式安全编码（`SecRTL-Gen` 14%–35%）仍有明显差距。
3. **第三代（2026 下半年，后端物理实现 + 端到端 RTL-to-GDS + 模拟版图）**：`PostEDA-Bench`、`PDAgent-Bench`、`PlaceReasoner-Bench`、`OpenLayout-Bench`、`AgentDRC`、`Industrial Floorplanning`、`CLOSER-Bench`、`SILICA-Bench`、`Build-A-Chip-Bench`、`Long-Horizon Analog Bench`、`AnalogLayoutWorld` 集中发布，反映出逻辑正确性与物理实现指标之间的差距：
   - **Build-A-Chip-Bench**（NVIDIA & ChipAgents, Oct 2026）：Claude Fable 5.1 为 **16.6%**，GPT-6 Astra 为 **8.7%**（功能与出 GDS 通过率达 65%–85%，但物理 PPA 达标率仅 10%–25%）。
   - **PostEDA-Bench**（May 2026）：多目标帕累托 PPA 调优最高为 **20.0%**，多步残余 DRC L2/L3 为 **2%–25%**。
   - **AnalogLayoutWorld**（Nov 2026）：91.1% 能产出 GDS，但同时满足 DRC/LVS/后仿真与质量要求的为 **21.3%**。
   - **Board HWE-Bench**（Mar 2026）：结合 2,914 份芯片手册设计板级原理图，最高通过率为 **8.15%**。

### 同名基准说明：3 个不同的 “HWE-Bench”
- **板级原理图 `HWE-Bench`**（`arXiv:2603.18102`, Mar 2026）：300 道开源硬件板级原理图 + 2,914 份 IC Datasheet，ERC + SPICE 仿真，早期 2026Q1 模型最高 8.15%。
- **北大仓库修 Bug `HWE-Bench`**（`arXiv:2604.14709`, Apr 2026）：6 个开源硬件仓库 417 条真实 PR（含香山、CVA6），v1.1 Kimi K3.1 Pro 达 92.6%（已接近饱和）。
- **RISC-V CPU 性能调优 `HWE Bench`**（`hwebench.com`, 2026）：在 3 块 FPGA 板上优化 RISC-V 核实际性能，展示当代旗舰跨开发板迁移时的性能回退。

---

## 一（续）、模型代际能力标尺（2024–2026.12）与基准真实价值重评

> **核心警示（防止“老模型低分错觉”）**：不同论文发布时间横跨 2023–2026 年底，所用测试模型相差 **2–3 个大代际**。例如 `GPT-4o`、`GPT-4.1`、`o1-preview`、`Claude 3.7` 在 2026 年底已是 1.5–2.5 年前的淘汰模型——**某篇旧论文报出 20%–30% 低分，往往只说明老模型弱，绝不代表它对今天的旗舰模型依然有难度！**

### 1.1 四代大模型编码与 Agent 能力标尺（截至 2026 年 12 月）

| 模型代际 | 时间窗口 | 代表模型 | 通用软件工程基准水位 | 对芯片基准的价值判定意义 |
| :--- | :--- | :--- | :--- | :--- |
| **Gen-0（已淘汰）** | 2023–2024 | `GPT-3.5 / 4 / 4o`、`o1-preview`、`Claude 3.5`、`Llama 3.1` | SWE-bench Verified ~30–50%，无成熟长程 Agent | 用该代报的低分已**完全失效**，必须降权审视（如原版 RealBench 测 o1-preview、Vhdl-RepoBench 测 GPT-4o） |
| **Gen-1（过时过渡代）** | 2025.01–2025.12 | `GPT-4.1`、`Claude 3.7 / 4 / 4.5`、`Gemini 2.5 Pro`、`DeepSeek-R1/V3`、`Qwen3` | SWE-bench Verified ~60–75%，早期单步/短程 Agent | 落后当代旗舰约 2 个大代际！当年 30% 左右的基准（如 `CVDP` 原版测 Claude 3.7 仅 34% / GPT-4.1 仅 29%）如今多已被打穿 |
| **Gen-2（2026H1 准前沿）** | 2026.01–2026.07 | `GPT-5.2 / 5.4 / 5.5 / 5.6 Sol`、`Claude Sonnet 4.6`、`Fable 5` (Jun)、`Opus 5` (Jul)、`Gemini 3 / 3.1 Pro`、`DeepSeek V4 Pro`、`Kimi K2.5/K2.6`、`Qwen3.5` | SWE-bench Verified 85–90%+，成熟 Codex / Claude Code 长程沙箱 | 半年前主力：单模块与常规前仿已高分（如 `Fable 5` 在 2h 模拟电路前仿已达 78%），但多目标物理 PPA 仍差 |
| **Gen-3（2026H2 当代旗舰）** | **2026.09–2026.12** | **`Claude Fable 5.1 / 5.2`** (Sep/Nov)、**`Claude Opus 5.5`** (Sep)、**`GPT-6 Astra / 6.1 Sol / 6.2 Astra`** (Sep–Nov)、**`Gemini 4 Neon / Argon / Hydrogen`**、**`Kimi K3 / K3.1 Pro`**、**`DeepSeek V4.1`** | SWE-bench Verified 饱和（90s 高段）；主战场转向 SWE-bench Pro (~89.9%) / Terminal-Bench 4 / FrontierCode 2.0 | **真标尺**：只有经 Gen-3 旗舰实测依然得分 <35%（或暴露跨工具泛化崩盘）的芯片基准，才具有长期硬核价值！ |

### 1.2 用 Gen-3 标尺重新审计 60 组芯片基准（四档真实价值定性）

1. **🔴 已过时 / 已被 Gen-3 打穿（Retired / Saturated，不再适合作为前沿主标尺）**：
   - **`CVDP v1.0 / v1.1 Heavy`**（NVIDIA, 2025.06）：2025 原论文测的 `GPT-4.1 (29%) / Claude 3.7 (34%)` 属于 Gen-1 老模型；2026 年底 `Opus 5.5` 在原始公开集上卡在 65%–70% 是因为 ChipAgents 形式化审计发现约 85% 旧题存在 Spec 与单测矛盾——**修正单测后 `Opus 5.5` 直接冲到 99%、`Kimi K3.1 Pro` 97%、轻量 `Haiku 5.5` 也达 92%**。客观定性：**历史里程碑，但 2026 年底已过时偏简单**。
   - **`VerilogEval v1/v2` & `RTLLM v2`**：92%–97% 彻底饱和且严重污染。
   - **`ChipBench`**（2026.01）：年初测 Gen-1 `Claude 4.5 Opus` 仅 30.7%，10 个月后已被新模型冲破 **90.6%** 逼近饱和。
   - **北大 `HWE-Bench`（按 Issue 修已知 Bug）**：v1.1 榜单 `Kimi K3.1 Pro` 已达 **92.6%**，说明“给定报错报告去修已知硬件 Bug”已被 Gen-3 Coding Agent 基本攻克。
   - **`CorrectBench` / `VerifLLMBench` / `EDA-Corpus` / `ChatEDA` / `ASIC-Agent-Bench`**：早期小规模基准，已被 2026 新一代基准全面取代。

2. **🟡 “老模型低分”与 Gen-2 局部难区（共 38 组，切忌把旧论文低分直接当成 Gen-3 仍难！）**：
   - **仅 Gen-0/1 或早期 Gen-2 评测（26 组待 Gen-3 复测）**：`RealBench`（测 `o1-preview`）、`Vhdl-RepoBench`（测 `GPT-4o`）、`RTL-BenchLS`（2026.06 测 `GPT-4o / Sonnet 4.5 / DeepSeek-v3.2 / Qwen3.5`）、`Pluto`（2025.10）、`RTL-OPT`（2026.01）、`CircuitSense`（2025 MLLM）、`AMSbench`（`Gemini 2.5 Pro`）、`FVEval / VeriDebug`（2024–25）、`Board HWE-Bench`（2026.03 测 `GPT-5.2 / Sonnet 4.5 / Gemini 3.1` 得 8.15%，虽结构性难但需 Gen-3 复测）。
   - **Gen-2 评测呈高分/分化（12 组）**：`Long-Horizon Analog` 用半年前的 Gen-2 `Fable 5` 就已达 **78.0%**，换今天 `Fable 5.2 / GPT-6.2 Astra` 极可能已临近 85%–90%+；`PostEDA-Bench` 的合成 DRC（85%–95%）与单目标 PPA（64.6%）换 Gen-3 也偏简单，**真正保值的只是多目标帕累托 PPA（20%）与多步残余 DRC（2%–25%）**；`CPU-Eval`（2026.11，测 Gen-2 `Opus 5` 总分 62.86% / CVA6 73.9%，但 SpinalHDL `VexRiscv` 仅 14.4%）与 `OmniLayout/PCBnet`（Gen-2 视觉抽网表仅 7%–9%）均在特定维度上保留区分度。

3. **🔥 经 Gen-3 当代旗舰真刀真枪实测、依然惨败的“真硬骨头”（Verified Hard on Gen-3，9 组）**：
   - **`Build-A-Chip-Bench`**（2026.10）：`Fable 5.1` **16.6%**、`GPT-6 Astra` **8.7%**（物理 PPA 达标率仅 10%–25%）。
   - **`DVBench`**（2026.11）：`Codex + GPT-6 Astra` **21.05%**、`GPT-6.1 Sol` **20.0%**（从零搭 UVM + 四维覆盖 ≥90% + 杀 10/10 变异体）。
   - **`AnalogLayoutWorld`**（2026.11）：含 `GPT-6 Astra` 共 13 套配置仅 **21.3%** 满足 DRC/LVS/后仿全验收。
   - **`AIChipBench`**（2026.11）：`GPT-6 Astra` & `Opus 5.5` **<17/100**，`Fable 5.1` ~25/100（万行加速器状态精确对齐 + Vivado 吞吐功耗）。
   - **`Industrial Floorplanning`**（2026.11）：`GPT-6 Astra` 仅 **31.17/100**（99 宏塞进 71% L 形版图 + 供电网阻挡）。
   - **`HWE Bench V2 (CPU Opt)`**（2026）：`Opus 5.5` / `GPT-6.2 Astra` 单板超人类，但**换 Vivado 暴跌（6,724 vs 人类 10,246）**——直接暴露 Gen-3 旗舰严重过拟合单一工具报告的致命缺陷！
   - **`AgentDRC`**（2026.11，空间多 Agent pass@1 仅 **30.4%**）、**`SILICA-Bench`**（ICLR'27 投稿，合法 ≥93% 但无系统 >1/3 题稳提 >5% PPA）、**`SecRTL-Bench`**（2026.11，实测 `GPT-6.1 Sol / GPT-6 Astra / Opus 5.5 / Gemini 4 Argon` 的 IP 级漏洞三合一标杆）。

4. **对我们造新 Bench 的三条防过时铁律（抗住未来 2 年 Gen-4 模型不被刷穿）**：
   - ① 绝不做“给明确指令/报错去修单点代码或调静态超参”的题（Gen-3 已 90%–99%）；
   - ② **强制加入“Seen 开发集 $\rightarrow$ Unseen 隐藏大电路/跨工艺/跨工具”泛化验收**（借鉴 `HWE Bench V2` 防过拟合思路）；
   - ③ 选无固定 100% 封顶的开放探索任务（**修改 P&R 底层 C++/CUDA 算法源码 `P&R-AlgoBench`**，或可持续随开源仓新 PR 动态生长的 **无提示未知 Bug 发现 `BlindBug-Bench`**）。

---

## 二、英伟达（NVIDIA）三代基准对比

| 代际 | 基准 | 数据来源与规模 | 配合软件 | 判分方式 | 最新模型表现 | 核心特点与局限 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 第 1 代 (2023–24) | **VerilogEval v1/v2** | 156 道 HDLBits 公开练习题 | Icarus Verilog | 仿真 pass@k | 前沿模型 92%–97%（已饱和） | 早期标准基准，但限于单文件、公开题源易污染、无物理指标 |
| 第 2 代 (2025–26) | **CVDP v1.0 / v1.1 Heavy** | 35 专家手写 783 题 + 40 GitHub 仓 100 Heavy（含 36 RISC-V） | 开源/商业双仿真器 | 隐藏 cocotb/SV 单测 + LLM Judge | 2025 原版 34% → 2026 Heavy 修正测试后 Opus 5.5 达 **99%** | 2026 年底审计发现 Heavy 原单测仅 7% 与题面完全一致且存在仓库记忆；不含物理 P&R |
| 第 3 代 (Oct 2026) | **Build-A-Chip-Bench** | 复杂工作负载 Spec（如 Qwen3-0.6B INT4 加速器）→ GDS | Verilator + **OpenROAD + Nangate45**（三容器隔离） | `mean(f × g × p)`：隐藏 VIP × (0 DRC & 0 Hold) × PPA | Claude Fable 5.1 **16.6%**，GPT-6 Astra **8.7%** | 采用 OpenROAD+Nangate45 开源底座；目前为半封闭榜单，12 步全流程较难单独剥离各环节瓶颈 |

---

## 三、全流程 9 大类别分类梳理（60 组条目 / 75+ 篇论文）

### 3.0 分类速查目录（9 大类别 · 60 组基准）

- **① 前端 RTL 与多语言（9 组｜单模块 97% 饱和 · 转向真实 CPU 核与多 HDL）**：**CVDP**、**CPU-Eval**、**RTL-BenchLS**、**ChipBench**、RealBench / ChipVerilog、NotSoTiny、TuRTLe、VHDL / Chisel、VerilogEval / RTLLM
- **② 验证、断言、波形与 Debug（9 组｜修已知 Bug 92% · 从零搭 UVM 仅 21%）**：**DVBench**、**HWE-Bench (Bug Repair)**、VeriBugBench、BluesFL、**AssertLLM2 / SVA**、CorrectBench / FIXME、VeriDebug / FVEval、WaveformQA、**GateTruth / BenchMT**
- **③ RTL-PPA 与时序收敛（5 组｜改 RTL 闭时序 53% · 换板泛化崩盘）**：**TicTacBench**、**RTL-OPT**、**HWE Bench (CPU Opt)**、Pluto、CktEvo / MetRex
- **④ 后端 P&R / 宏摆放 / DRC / 日志（11 组｜2026 热点爆发 · 多目标 PPA 仅 20% / 残余 DRC 2–30%）**：**PostEDA-Bench**、**PDAgent-Bench**、**PlaceReasoner-Bench**、OpenLayout-Bench、**AgentDRC**、Industrial Floorplan、**ORFS-Agent / AuDoPEDA**、**ChiPBench**、OR-AutoTuner / AutoDMP、EDATracer、EDA-Corpus / ChatEDA
- **⑤ 端到端 RTL-to-GDS（5 组｜Build-A-Chip 16.6% · 暴露逻辑-物理鸿沟）**：**Build-A-Chip**、**SILICA-Bench**、**CLOSER-Bench**、**FluxBench**、ASIC-Agent-Bench
- **⑥ HLS / FPGA / 加速器 / 体系结构（6 组｜拓展至异构 SoC 协同与 8 仿真器体系结构）**：**HSCO-Bench**、**ArchEval**、**AIChipBench**、Bench4HLS、HLS-Eval / HLS Repair、PyHDL-Eval
- **⑦ 硬件安全与 CWE（4 组｜功能 75%+ 但隐式安全仅 14%–35%）**：**HardSecBench**、**SecRTL-Bench**、SecRTL-Gen、HarmChip / TrojanInS
- **⑧ 模拟电路（AMS）与 PCB 板级（7 组｜模拟版图 21.3% · 板级原理图仅 8.15%）**：**Long-Horizon Analog**、**AnalogLayoutWorld**、**Board HWE-Bench**、OmniLayout / PCBnet、**CircuitSense**、AMSbench / AnalogCoder、LOADBench / FALCON
- **⑨ 多模态 QA / MCP / DFT / ML-EDA（4 组｜3,614 多模态 QA · DFT/ATPG Agent 尚蓝海）**：**MMCircuitEval**、HW-MCP-Bench、**Testyard (DFT)**、CircuitNet 3.0 / ForgeEDA

### 类别 1：前端 RTL 代码生成与多语言 HDL（Frontend RTL & Multi-HDL）（共 9 组）
> 【① 前端 RTL 代码生成与多语言】单模块 VerilogEval/RTLLM 已彻底饱和（92%–97%），2026 年全面转向真实 CPU 核（CPU-Eval）、万级形式化题库（RTL-BenchLS）、Tiny Tapeout 动态更新基准（NotSoTiny）与 VHDL/Chisel/SpinalHDL 跨语言评测。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **CVDP v1.0 & v1.1 Heavy**<br/>NVIDIA Research & Turing · arXiv:2506.14074 (2025–2026)<br/>[arXiv 2506.14074](https://arxiv.org/abs/2506.14074) · [GitHub](https://github.com/NVlabs/cvdp_benchmark) · [HuggingFace](https://huggingface.co/datasets/nvidia/cvdp-benchmark-dataset) | 开源+商业 | 原版 783 题由约 35 名 4+ 年经验硬件工程师从零手写（1,313 题筛出）；v1.1 Heavy 100 题改自 40 个 GitHub 公开仓库（含 13 个 RISC-V 核共 36 题，人为注错/改需求）。 | Non-Agentic 单轮代码生成 + Agentic Docker 沙箱多轮工具交互（可改多文件并运行工具）。 | 分 no_commercial（Icarus / Verilator / cocotb）与 commercial（VCS / Xcelium 等商业仿真器）双子集。 | 隐藏 cocotb / SystemVerilog 测试套 pass@k；理解问答类用 BLEU + LLM-as-Judge；公开集隐藏标准答案防泄题。 | 2025 原论文 Claude 3.7 pass@1 34%、GPT-4.1 29%（Agentic 21%）；2026 年底 ChipAgents 形式化审计修正单测后，Heavy 子集 Opus 5.5 达 99%、Kimi K3.1 Pro 97%、Haiku 5.5 92%。 | 仅停留在前端功能仿真，零物理后端 P&R；ChipAgents 审计曝出 Heavy 子集仅 7% 题面与测试完全一致且存在 GitHub 记忆污染。 |
| **CPU-Eval**<br/>学术界 (JST) · arXiv:2611.32405 (Nov 2026)<br/>[arXiv 2611.32405](https://arxiv.org/abs/2611.32405) · [GitHub](https://github.com/next-edge-ai-ishihara/cpu-eval) | 开源 | 6 颗真实 CPU：CVA6、Ibex、VeeR EL2、Rift2Core（SystemVerilog）、BOOM（Chisel）、VexRiscv（SpinalHDL），子模块中位 106 行、均值 287 行。 | 单轮/多采样（k=1, 10）根据模块规格书生成对应 HDL 子模块，替换回原 CPU 工程中验证。 | 全开源：Verilator + Chisel (sbt/Mill) + SpinalHDL 构建与仿真环境。 | 编译通过 + 跑原 CPU 真实回归测试与等价验证，按 pass@1 / pass@10 统计；人工逐题核查 prompt 完整度与测试有效性。 | 7 个前沿模型均分 pass@1 仅 31.35%（比 VerilogEval v2 低 45.14 个百分点）；Opus 5 总分 62.86%（CVA6 73.9%、BOOM 57.3%、VexRiscv 仅 14.4%）；GPT-5.6 Sol 47.46%。 | 仍是已知接口的子模块生成（非从零整核设计或后端物理 PPA），开源仓库源码同样面临长期污染风险。 |
| **RTL-BenchLS**<br/>学术界 · arXiv:2606.08976 (Jun 2026)<br/>[arXiv 2606.08976](https://arxiv.org/html/2606.08976) | 开源 | 5 类来源共 10,028 个形式化验证通过的 Verilog 设计（含 25+ 真实 GitHub 仓库抽取的 971 模块、590 个 Issue-PR 对及过滤后的语料）。 | 单轮及多步推理 LLM 评测（测 GPT-4o / Claude Sonnet 4.5 / DeepSeek-v3.2 / Qwen3.5-397B 等 8 模型）。 | 全开源：Yosys + 形式化等价检查（CEC / EQY），无需手写 testbench。 | 100% 自动形式化等价证明（比对生成 RTL 与原始设计的功能等价性），突破“缺高质量人工 testbench”的扩量瓶颈。 | 极有区分度：最强模型在自然语言往返推理仅 ~23%，掩码推理 ~28%，真实仓库 Issue 修复仅 ~12%。 | 形式化等价对超大规模深时序状态机存在求解超时局限，且未涉及综合后物理 P&R 指标。 |
| **ChipBench**<br/>学术界 · arXiv:2601.21448 (Jan 2026, Nov 2026 修订)<br/>[arXiv 2601.21448](https://arxiv.org/abs/2601.21448) · [GitHub](https://github.com/zhongkaiyu/ChipBench) | 开源 | 44 个层次化模块（来自 OJ 平台 + 开源 CPU IP 如 OpenMIPS 等）+ 89 个注错调试实例 + 132 个跨语言参考模型样本。 | 单轮/1-shot 生成与基于波形的调试（支持 OpenAI / Claude / DeepSeek / Gemini / vLLM）。 | 开源仿真器（Icarus Verilog / Verilator）+ Python / SystemC / CXXRTL 跨语言一致性校验。 | 定向测试 + 1,000+ 随机向量仿真，要求与黄金参考模型输出一致；2026.11 已采纳 ChipAgents 审计修正测试竞态与坏题。 | 2026.01 初版 Claude 4.5 Opus 生成仅 30.74%、CPU IP <22.2%、Python 参考模型 13.3%；到 2026.10 前沿模型已冲破 90.6%（ChipAgents 报告 Opus 5.5 审计版逼近饱和）。 | 截至 2026 年底在顶尖模型上已接近饱和，且存在与 RTLLM/开源仓重叠的污染问题；无后端物理指标。 |
| **RealBench & ChipVerilog & GRADE-RTL**<br/>IPRC-DIP (2507.16200) · MLCAD'26 (2607.13079) · arXiv:2609.25335<br/>[RealBench](https://arxiv.org/abs/2507.16200) · [ChipVerilog](https://arxiv.org/abs/2607.13079) · [GRADE-RTL](https://arxiv.org/abs/2609.25335) | 开源 | RealBench 含 4 个工业开源 IP（64 题+多模态规格书）；ChipVerilog 取自 OpenCores 5 大家族 64 目标（OR1200/FPU/MIPS-16/I2C/CORDIC，多超千行）；GRADE-RTL 含 10 个 OpenCores 多模块 IP。 | 单轮生成或受控 3 轮报错反馈修复（GRADE-RTL 仅返最早失败阶段摘要，K=3 预算）。 | 开源为主：Verilator / Icarus + Yosys 形式化等价（GRADE-RTL 另接 FPGA 与 65nm ASIC 综合流）。 | 100% 行覆盖率 testbench + 形式化等价检查；GRADE-RTL 设端口/编译/展开/完整度/等价 5 阶段严苛漏斗。 | RealBench 上 o1-preview 模块级 13.3%、系统级 0%；ChipVerilog 上 DeepSeek V4 Pro 45.94%，暴露跨模块“握手协议漂移”。 | 主体仍是前端逻辑正确性验证，未涉及物理布局布线、拥塞与布线后时序收敛。 |
| **NotSoTiny**<br/>BSC / Tiny Tapeout · arXiv:2512.20823 (Dec 2025)<br/>[arXiv 2512.20823](https://arxiv.org/abs/2512.20823) | 开源 | 数百个 Tiny Tapeout 开源流片项目，自动流水线完成去重、时间戳切分与可运行校验。 | 上下文感知的模块级 RTL 生成与补全（面向通用代码模型与推理模型）。 | 全开源：Verilator / Icarus Verilog + Yosys 综合校验。 | 原生项目测试平台仿真通过率 + 综合可实现性校验，按发布时间轴防训练数据污染。 | 显著难于 VerilogEval，暴露模型在真实流片项目的上下文接口与时序约束理解上的短板。 | Tiny Tapeout 单个项目芯片面积与门数偏小，且不评测后端物理调优。 |
| **TuRTLe (Unified RTL Evaluation)**<br/>Barcelona Supercomputing Center · MLCAD'25 · arXiv:2504.01986<br/>[arXiv 2504.01986](https://arxiv.org/abs/2504.01986) · [GitHub](https://github.com/HPAI-BSC/TuRTLe) | 开源 | 汇总整合 VerilogEval v2 + RTLLM v1.1/2.0 + VGen + RTL-Repo + NotSoTiny 等主流开源题库。 | 统一推理接口批量对比 40 个开源 LLM（Base 补全模型、Instruct 指令模型、推理模型）。 | 全开源容器栈：Verilator + Yosys + OpenLane / LibreLane。 | 四级流水线指标：语法通过率 → 功能仿真 pass@k → 逻辑综合成功率 → 综合后 PPA 与精确行补全。 | DeepSeek-R1 等推理模型领跑功能与综合；发现 Base 模型强于代码补全、Instruct 模型强于 Spec-to-RTL。 | 侧重单轮生成后的静态综合评估，不包含多轮 Agent 工具交互与后端物理布局布线调优。 |
| **Vhdl-RepoBench & VHDLSuite & ChiselEval**<br/>IEEE LAD'26 (2610.05380) · arXiv:2606.13735 · CodeV (2407.10424)<br/>[Vhdl-RepoBench](https://arxiv.org/abs/2610.05380) · [VHDLSuite](https://arxiv.org/abs/2606.13735) · [ChiselEval (CodeV)](https://arxiv.org/html/2407.10424v5) | 开源 | Vhdl-RepoBench 含 ~100 个开源 VHDL 仓库（2.5k 文件、500 testbench）；VHDLSuite 经自动翻译与校验得 206 题；ChiselEval 将 VerilogEval 156 题重写为 Chisel。 | 支持行补全、块补全、仓库级 Spec-to-Module、仓库摘要，以及 Reflexion / CoDes 等多步方法。 | 全开源：GHDL + VUnit（VHDL 仿真）；Chisel / Verilator（ChiselEval）。 | 编译 + 自校验 testbench 仿真 pass@1 / Exact Match / ROUGE-L，检验跨文件依赖与严格强类型语义。 | Vhdl-RepoBench 仓库级 Spec-to-Module 上 GPT-4o 仅 19.8% pass@1（单模块 41.3%），显著低于 Verilog。 | 聚焦非 Verilog 语法与功能仿真，不含后端综合/布线物理指标。 |
| **VerilogEval v1/v2 & RTLLM v1/v2 & RTL-Repo**<br/>NVIDIA (ICCAD'23/TODAES'25) · HKUST (ICCAD'24) · LAD'24<br/>[VerilogEval v2](https://arxiv.org/abs/2408.11053) · [NVlabs GitHub](https://github.com/NVlabs/verilog-eval) · [OpenLLM-RTL / RTLLM2](https://arxiv.org/html/2503.15112) | 开源 | VerilogEval 取自 HDLBits 156 道教学练习题；RTLLM v2.0 含 50 个手写算术/控制模块（部分源自牛客题库）；RTL-Repo 取自 GitHub 仓库行补全。 | 单轮代码补全（Code Completion）或对话式 Spec-to-RTL 生成（支持 ICL few-shot）。 | 开源 Icarus Verilog / Verilator 仿真（RTLLM 原始综合质量环节曾用 Synopsys DC，社区常换 Yosys）。 | 编译通过 + 配套 testbench 仿真 pass@k；GateTruth 审计曝出 RTLLM v2 有 72% 题目单测变异杀伤率低于 95%。 | 2026 前沿模型在 VerilogEval v2 上 Opus 5 达 92.7% pass@1 / 95.5% pass@10，GPT-5.6 Sol 90.2% / 94.2%，已彻底饱和且严重记忆污染。 | 扁平单文件、已趋于饱和、存在数据污染与单测覆盖不足问题，仅适合作为基础回归底线。 |

### 类别 2：验证、断言、波形推理与 Debug（Verification, Assertion, Waveform & Debug）（共 9 组）
> 【② 验证、断言、波形与 Debug】修已知 Bug 已接近饱和（北大 HWE-Bench 92.6%、CVDP Heavy 审计版 99%）；真正难的是从零建整套 UVM 验证环境（DVBench 仅 21%）、大核故障定位（BluesFL 20%）、复杂波形推理（WaveformQA）与无提示的规范级未知 Bug 挖掘。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **DVBench (End-to-End UVM Verification)**<br/>学术界 · arXiv:2611.25066 (Nov 2026)<br/>[arXiv 2611.25066](https://arxiv.org/abs/2611.25066) | 商业/闭源 | 9 个功能领域 × 5 个难度等级共 95 道任务（从基础逻辑到集成子系统），每题附黄金 RTL + 10 个注错变异体。 | 多轮 Coding Agent（Codex CLI / Claude Code 等共 13 种 Agent-模型组合）在带仿真器的沙箱中独立搭建并调试 UVM。 | 商业仿真器：Synopsys VCS + UVM 标准库 + 覆盖率插桩环境。 | 全过硬门禁：编译通过 + 黄金 RTL 零报错 + 行/条件/分支/翻转四维覆盖率全 ≥90% + 杀掉 10/10 变异 Bug + 参考模型输出严格匹配。 | 极有区分度：最强 Codex + GPT-6 Astra 总成功率仅 21.05%（20/95），Codex + GPT-6.1 Sol 20.00%，Claude Code + GPT-6 Astra 18.95%。 | 绑定商业 Synopsys VCS（社区复现成本高），且未涵盖后端物理级门网表后仿。 |
| **HWE-Bench (Real-World Hardware Bug Repair)**<br/>北京大学 Liang 组 · arXiv:2604.14709 (Apr 2026, v1.1 Nov 2026)<br/>[arXiv 2604.14709](https://arxiv.org/abs/2604.14709) · [GitHub](https://github.com/pku-liang/hwe-bench) · [v1.1 Release](https://pku-liang.github.io/hwe-bench/v1.1.html) | 开源+商业 | 从 6 个顶级开源硬件仓 3 万+ PR 中筛出 417 例：OpenTitan(245)、香山 XiangShan(54)、Ibex(35)、CVA6(35)、Rocket Chip(32)、Caliptra(16)，跨 V/SV 与 Chisel。 | 容器化多轮 Coding Agent（评估 7 模型 × 4 Agent 框，含 Kimi Code / Claude Code 等），输入真实 Issue/Bug 报告，输出代码补丁。 | Verilator（5 个仓）+ Synopsys VCS（OpenTitan 245 题）；全 Docker 隔离回归环境。 | 原生仿真 Fail-to-Pass 校验（在出错 Commit 必挂、打完 Agent Patch 必过），v1.1 于 2026.11 审计修订了 208 题测试与题面。 | 2026.04 初版最佳 70.7%（小核 >90%，复杂 SoC <65%）；2026.11 v1.1 榜单 Kimi K3.1 Pro 已达 92.6%、Kimi K3 达 87.1%。 | 考的是“已告知 Bug 报告去修”，而非无提示主动挖掘未知 Bug；历史公开 PR 存在被大模型背过的风险，OpenTitan 子集依赖商业 VCS。 |
| **VeriBugBench**<br/>学术界 · arXiv:2609.18022 (Sep 2026)<br/>[arXiv 2609.18022](https://arxiv.org/abs/2609.18022) | 开源 | 45 个开源 Verilog 项目经实证故障注入 + LLM 增强激励筛选，得到 2,608 个在输出端口可观测的单故障实例。 | 面向 RTL 故障定位与自动修复 Agent / 模型，提供故障源码、精确出错行标注与可执行测试配置。 | 全开源：Icarus Verilog / Verilator 仿真 + 覆盖率与迹多样性评估脚本。 | 源码级出错位置真值比对 + 增强后测试平台执行通过率（过滤掉不可观测的等价/静音变异）。 | 增强测试将项目级平均故障可观测性从 36.01% 提至 39.54%，为大规模 RTL Debug 提供高通量评测集。 | 以人为注入单故障为主，较难覆盖真实大核里跨多模块耦合的并发/特权态缺陷。 |
| **BluesFL (Processor Co-Sim Fault Localization)**<br/>学术界 · arXiv:2605.17290 (May 2026)<br/>[arXiv 2605.17290](https://arxiv.org/abs/2605.17290) | 开源 | lowRISC Ibex 处理器（~19 KLoC SystemVerilog）按实证规则注入 119 个可由 CoreMark 触发的功能 Bug。 | 结合指令导向块级切片与 LLM 推理定位（对比 Agentless、LiK 与传统频谱定位 Tarantula/Ochiai）。 | 全开源：Ibex RTL 仿真 + RISC-V 指令集黄金参考模型（Spike / 协仿真框架）+ CoreMark 负载。 | 按定位候选列表的 Top-1 / Top-5 / Top-10 精确命中真实注入故障行计数。 | 难度极高：传统频谱定位仅 3/119，Agentless 仅 13/119，作者提出的 BluesFL 最高 Top-1 也仅 24/119（20.2%）。 | 仅覆盖单个处理器核（Ibex）与单点注入故障，且只做到定位未做闭环修复。 |
| **AssertLLM2 & AssertEval & AssertionBench & SVA-Eval**<br/>港科大 / 东南大学等 · arXiv:2605.27472 / 2503.15112 / 2406.18627 / 2503.04057<br/>[AssertLLM2](https://arxiv.org/html/2605.27472v1) · [AssertEval](https://arxiv.org/html/2503.15112) · [SVA-Eval](https://arxiv.org/html/2503.04057) | 商业/闭源 | AssertLLM2 含 83 个真实设计（13 类）+ 黄金 RTL + 20 组单 Bug 变异体；AssertEval 18 设计；SVA-Eval 含 877 合成 + 38 人工 RTLLM 断言失败样本。 | 多 LLM 协同管线或专有微调模型（如 AssertSolver），区分仅给 Spec（预防）与给 Spec+故障 RTL（检出）两种设定。 | 形式化属性验证依赖商业工具（Cadence JasperGold 等 FPV），SVA-Eval 用仿真日志。 | 四维严查：语法可展开率 + 黄金 RTL 形式化证明（Proven/CEX）+ COI/证明覆盖率 + 变异 Bug 杀伤率（Kill Ratio）。 | AssertLLM2 揭示前沿模型语法 80–95%、COI 覆盖 >60%，但真实缺陷检出率明显偏低；AssertSolver 在 SVA-Eval 修断言失败达 88.54% pass@1。 | 形式化验证引擎强依赖商业 JasperGold License，开源社区复现门槛高；不含后端物理违例。 |
| **CorrectBench & VerifLLMBench & FIXME**<br/>TUM (DATE'25) · DVCon'25 · arXiv:2507.04276 (2024–2025)<br/>[CorrectBench](https://arxiv.org/abs/2411.08510) · [FIXME](https://arxiv.org/html/2507.04276) · [VerifLLMBench](http://people.ece.umn.edu/~luo../jsartori/papers/dvcon25.pdf) | 开源+商业 | FIXME 含 180 道 100% 真实流片设计验证题（3 难度 × 6 子域）；CorrectBench 基于经典数字电路；VerifLLMBench 含 5 个小验证电路。 | 仿真报错反馈闭环（自验证+自纠错 Prompt 迭代），测试 GPT-4o / Gemini 1.5 Pro / Llama 等。 | 开源仿真器（Icarus/Verilator）为主；VerifLLMBench UVM 覆盖率与 Lint 涉及商业仿真栈。 | 编译通过率、功能/代码覆盖率、Lint 警告数，以及用变异 RTL 检验生成单测的缺陷检出率（Eval2）。 | CorrectBench 显著超越单轮生成；VerifLLMBench 仅 5 个小电路上 GPT-4o 平均覆盖率 70.6%、Gemini 79.3%。 | 在规模与工业难度上已被 2026 年底的 DVBench（95 题严格 UVM 门禁）全面超越。 |
| **VeriDebug & FVEval (ProofLoop)**<br/>港城大 (2504.19099) · DATE'25 (2410.23299)<br/>[VeriDebug](https://arxiv.org/abs/2504.19099) · [FVEval](https://arxiv.org/abs/2410.23299) | 开源+商业 | VeriDebug 构造含错误定位与分类标注的 Verilog Debug 集；FVEval 含手工设计的 SVA 翻译与 RTL 形式化推理题。 | VeriDebug 用对比嵌入检索 + 引导修复模型；FVEval 测零样本与 ProofLoop 形式化反例反馈迭代。 | VeriDebug 用开源仿真器；FVEval 依赖商业形式化工具（JasperGold）。 | VeriDebug 测定位 Acc@1 与仿真修复 pass@k；FVEval 测形式化工具数学证明通过率（pass@1/10）。 | VeriDebug 专用模型定位 67.2%、修复 64.7%；FVEval 上早期模型零样本极低，迭代 ProofLoop 可翻倍但仍远未饱和。 | 题量相对偏小，仅覆盖前端逻辑 Bug / 形式化属性，不含物理时序与 DRC 调试。 |
| **WaveformQA**<br/>学术界 · arXiv:2607.20638 (Jul 2026)<br/>[arXiv 2607.20638](https://arxiv.org/abs/2607.20638) | 开源 | 从开源 RISC-V 处理器真实仿真波形中程序化生成 360 道带精确真值的问答（8 类难度，含多信号关联与事件先后顺序）。 | 直接给大模型原始 VCD 文本或事件时间 JSON 表示，评测单轮推理与长上下文衰减。 | 全开源：开源 RISC-V 仿真产生 VCD + 程序化真值解析脚本。 | 精确程序化真值比对（Exact Accuracy），对比不同波形序列化格式与跳变密度下的精度变化。 | 简单查询尚可，复杂多步时序问题精度剧烈下滑；改用 JSON 事件流表示比原始 VCD 提分 37%–53%。 | 目前波形仅来自 RISC-V 核（未覆盖总线协议/存储控制器），且属于纯 QA 而非闭环波形 Debug。 |
| **GateTruth & RTL-BenchMT**<br/>arXiv:2608.12635 (Aug 2026) · DAC'26 (arXiv:2605.15537)<br/>[GateTruth](https://arxiv.org/abs/2608.12635) · [RTL-BenchMT (DAC'26)](https://arxiv.org/html/2605.15537) | 开源 | GateTruth 自建 68 题双轨参考集（60 生成+8 修复）并审计 RTLLM v2.0 与 CVDP；RTL-BenchMT 审计主流 RTL 基准的缺陷与过拟合案例。 | 确定性语义变异注入引擎 + Agent 辅助分析修订流水线。 | 全开源：行为仿真器 + 确定性综合与时序门禁 + 变异测试框架。 | 核心指标为变异杀伤率（Mutation Kill Rate，要求 ≥95%，只计行为仿真杀伤、剔除等价变异）；严格执行功能门禁而非加权平均。 | 审计发现：RTLLM v2.0 公开测试集中有 72% 题目变异检出率低于 95%，甚至有 3 题杀伤率为 0%（连主输出取反都抓不住）、1 题黄金答案自己都跑不过单测。 | 属于基准质检与维护基础设施（极值得所有新 Benchmark 论文强制接入作为质量背书！）。 |

### 类别 3：RTL-PPA 重构与时序收敛（Synthesis, RTL-PPA & Timing Closure）（共 5 组）
> 【③ RTL-PPA 优化与时序收敛】给定功能正确但 PPA 很烂的 RTL，考模型改微架构/流水线以通过布线后时序收敛（TicTacBench 53.3%）、逼近专家 PPA（RTL-OPT / Pluto / CktEvo），或在 FPGA 上卷整颗 RISC-V 核性能（HWE Bench CPU Opt 揭露换板崩盘现象）。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **TicTacBench (Post-PnR RTL Timing Closure)**<br/>学术界 · arXiv:2609.23363 (Sep 2026)<br/>[arXiv 2609.23363](https://arxiv.org/abs/2609.23363) · [GitHub](https://github.com/observerw/TicTacBench) | 开源 | 从 RTLLM 2.0 与 RTL-OPT 90 题中筛出 25 个关键路径有优化空间的设计 + 5 个允许增加固定拍数的变体 = 30 题。 | 沙箱化多轮 Coding Agent（测 GPT-5.4 / Sonnet 4.6 / DeepSeek V4 Pro / Kimi K2.6 / GLM 5.1 / Qwen 3.5 等 8 模型超 300 次运行）；探索期仅限调用有限次布线前 STA。 | 全开源容器流：Yosys（综合）+ SymbiYosys（形式化等价检查）+ LibreLane / OpenROAD / OpenSTA（布线后签核）。 | 严格等价门禁（SymbiYosys 验证同周期或指定拍数偏移等价）+ 干净环境独立重跑全流 P&R，WNS=0 才算收敛；另报 ECP、ADP、EDDP。 | 最强 GPT-5.4 Agent 时序收敛率仅 53.3%，且几乎所有 Agent 都出现 ADP（面积延迟积）恶化（平均 -7.18%）；加指导流程 TicTacSkill 可再提 9%。 | 目前仅限单模块、单时钟域电路，尚未覆盖多时钟域（CDC）、带 SRAM 宏单元的处理器核及同步后端调参。 |
| **RTL-OPT & Dr. RTL**<br/>香港科技大学 HKUST · DAC'26 (2601.01765) / ICCAD'26<br/>[arXiv 2601.01765](https://arxiv.org/abs/2601.01765) | 商业/闭源 | 36 对手工设计的数字电路（组合逻辑、流水线数据通路、FSM、存储接口），每题含低效起点与工业专家参考上限。 | 单轮重构与工具闭环自进化 Agent（后续 Dr. RTL 引入群组相对技能自进化）。 | 商业综合工具链：Synopsys Design Compiler（DC）+ 工业形式化等价检查（CEC）。 | CEC 形式化等价硬门禁 + 综合后面积、功耗、WNS/TNS 与专家参考版本的相对 PPA 差距。 | 通用大模型裸跑极难达到专家上限，常在改逻辑时引入时序倒退；指出弱开源综合流易产生误判。 | ① 止步逻辑综合，未跑 P&R 物理布局布线与 DRC；② 强绑定闭源 Synopsys DC，社区复现门槛高。 |
| **HWE Bench V2 (RISC-V CPU Microarch Opt)**<br/>hwebench.com (2026, 开源仓库与预注册实验)<br/>[官网与榜单](https://hwebench.com/) | 开源+商业 | 单一起点软核 V0（5.4 MHz，12,312 LUT4），对照 10 颗开源人类参考核（最强 VexRiscv MaxPerf），另设 5+15 个隐藏 Embench-IoT 评测程序。 | 8 套前沿 Agent-CLI 系统（Claude Code / Codex CLI 跑 Opus 5.5、GPT-6.2 Astra/Sol、Sonnet 5.5 等），每系统独立跑 6 次 × 15 轮 × 3 尝试。 | 形式化校验 + 指令集协仿真 + Gowin EDA（GW2A-18 FPGA 时序签核）+ AMD Vivado（Artix-7 跨平台复测）。 | 硬门禁（形式化+协仿真+带访存停顿的真实厂商时序）+ 5 个隐藏程序吞吐几何平均（Fmax × 隐藏 IPC）；另做 135 次随机改代码对照（0 接受）。 | Gowin 上 Opus 5.5(7,024) 与 GPT-6.2 Astra(6,953) 均超越人类最强 VexRiscv(6,216)；但换到 Vivado Artix-7 后，人类飙到 10,246，Opus 5.5 反跌至 6,724（严重过拟合单一工具时序报告！）。 | 只有单一 RV32IM 软核与 FPGA 流程（未跑 ASIC 布局布线与功耗），但其“预注册 + 6 次重复 + 隐藏程序 + 跨平台复测”方法论堪称 2026 评测严谨度典范。 |
| **Pluto (Hardware Code Efficiency Benchmark)**<br/>ICLR 2026 · arXiv:2510.14756<br/>[arXiv 2510.14756](https://arxiv.org/abs/2510.14756) | 开源 | 114 题整合自开源项目、ChipDev、RTLRewriter、RTLLM 与 VerilogEval，每题配未优化基线 + 面积/延迟/功耗 3 个手写专家版。 | 单轮 Spec-to-RTL 生成，支持周期无关的时序优化（允许改变流水线拍数）。 | 开源仿真（时钟周期无关自检 testbench）+ 逻辑综合工具测面积/延迟/功耗。 | 自检单测功能等价 + eff@1（相对于专家帕累托前沿的面积/延迟/功耗效率比）。 | 前沿 LLM 功能 pass@1 可达 78.3%，但综合效率明显落后专家（面积 63.8%、延迟 65.9%、功耗 64.0%）。 | 止步逻辑综合、模块规模偏中小，且部分题目源自公开练习平台。 |
| **CktEvo & MetRex**<br/>arXiv:2603.08718 (Mar 2026) · ASP-DAC'25 (MetRex)<br/>[CktEvo arXiv](https://arxiv.org/abs/2603.08718) | 开源+商业 | CktEvo 打包多个真实开源多文件 Verilog IP 仓库；MetRex 构建 Verilog 代码-综合指标推理数据集。 | CktEvo 采用闭环工具反馈迭代演化 Agent（测试 DeepSeek-v3 / GPT-4o / Qwen3-coder）。 | CktEvo 同时验证开源 Yosys 与商业 Synopsys Design Compiler（compile_ultra）双工具链。 | 功能等价校验 + 跨文件修改后的综合 PPA 持续提升曲线。 | 证明在已功能完整的真实多文件 IP 仓库上，无人工干预的 LLM 迭代演化仍可挖出可观 PPA 空间。 | 同样止步综合层，未推进到物理布局布线与拥塞/DRC 签核。 |

### 类别 4：后端物理实现：P&R / 宏摆放 / DRC / ECO / 日志诊断（Backend Physical Design）（共 11 组）
> 【④ 后端物理实现：P&R / 宏摆放 / DRC / 日志】2026 下半年密集爆发（PostEDA-Bench / PDAgent-Bench / PlaceReasoner / OpenLayout / AgentDRC / Industrial Floorplanning），但前沿模型得分普遍极低（多目标 PPA 20%、多步残余 DRC 2%–30%、大芯片布图 31/100），是做“新方法/RL 刷榜”的黄金赛道！
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **PostEDA-Bench（OpenROAD 后端 PPA + DRC 标杆）**<br/>学术界 · arXiv:2605.06936 (May 2026, 已开源)<br/>[arXiv 2605.06936](https://arxiv.org/html/2605.06936v4) · [GitHub](https://github.com/pengjas/posteda-bench) | 开源+商业 | 从 RTLLM v2(50)、VerilogEval(156)、OpenCores(1,283) 映射 ASAP7 筛出 >300 门非重复设计，网格扫描出帕累托前沿并施加受控劣化，共 145 题（DRC 人工校验最小步数）。 | 容器化多轮 Agent（测 ReAct / Proposer-Critic / ORFS-Agent / Reflexion / ToT × 9 款商用与开源模型，另测视觉版图 VLM 增广），每题跑 5 次。 | 开源 OpenROAD (ORFS + ASAP7) 为主 + 商业 Synopsys DC + Cadence Innovus 双支持；Agent 通过 4 个沙箱工具读/改配置、约束、RTL 与版图。 | PPA 要求全部目标达标 + 改 RTL 必过功能单测，报成功率 SR 与归一化进步分 NIS（劣化约束扣负分防投机）；DRC 要求 0 残余违例（SR / VRR）。 | 不同子任务分化明显：合成 DRC 最高 95%，但多步 DRC-Reasoning L2/L3 降至 2%–25%；PPA-Mono 最高 64.6%，但 PPA-Multi 最高仅 20.0%（ORFS+Qwen3.5-122B），Opus 5 在多目标上甚至拿到负分（NIS -1.39）！视觉版图可提升 DRC 成功率。 | 与原 Track A 高度重叠（直接竞品！）；但设计规模仍偏中小（>300 门起，不含带多块 SRAM 宏单元的十万门级大核），且在多目标与多步 DRC 上留出巨大刷榜空间。 |
| **PDAgent-Bench (LLM/VLM Physical Design)**<br/>学术界 · arXiv:2606.17253 (Jun 2026)<br/>[arXiv 2606.17253](https://arxiv.org/html/2606.17253v6) | 开源+商业 | 353 道精心筛选题（概念题 + 真实工业后端产物，配专家校验参考答案与可执行脚本），宏摆放子集复用 5 个 ChiPBench 设计。 | 评测 11 款前沿 LLM/VLM（含 GPT-5.5 等）+ 人类技能增强（Skill-enhanced）多 Agent 闭环工作流。 | 隐私保护接入商业流（Cadence Innovus / Synopsys ICC2 / PrimeTime / Formality, TSMC 28nm）+ 开源 OpenROAD（Nangate45 / ASAP7）。 | 概念/根因题专家参照评分；脚本题测可执行 pass@1/5；全流程与宏摆放按真实布线后 PPA 与 7 种解析/RL 布局算法横向对比。 | GPT-5.5 根因分析达 73.3%，但所有模型脚本生成 pass@1 <50%、ECO <60%；注入专家 Skill 后 8B VLM 宏摆放即可匹敌或超越 DREAMPlace / AutoDMP / AlphaChip。 | 商业 28nm 部分需工业授权复现，公开版落地在 OpenROAD 上。 |
| **PlaceReasoner-Bench & PlaceReasoner-Beta**<br/>学术界 · arXiv:2609.21263 (Sep 2026)<br/>[arXiv 2609.21263](https://arxiv.org/abs/2609.21263) | 开源 | 8 个开源 RTL 含宏设计 × 2 种长宽比（1:1 与 2:1，60% 目标利用率）= 16 道标准化宏摆放任务。 | VLM 规划器看版图视觉图 + 连接拓扑生成候选布局，经几何校验器、早期物理校验器与布线后优化器闭环迭代。 | 100% 开源：开源 RTL + 开源工艺库 + OpenROAD 完整布局布线与 DRC 签核。 | 强制几何合法 + 布线后 DRC-clean 硬门禁，最终按布线后真实 TNS/WNS、线长与 PPA 排名（拒绝仅用布线前 HPWL 代理）。 | PlaceReasoner-Beta 在全部 1:1 方形任务上拿下 DRC-clean 最优时序，布线后 TNS 较经典基线降低 61.2%（1:1）和 53.0%（2:1）。 | 目前仅 8 个设计（16 题）且只动宏坐标，不联动综合参数与 RTL 架构修改。 |
| **OpenLayout & OpenLayout-Bench**<br/>学术界 · arXiv:2611.18517 (Nov 2026)<br/>[arXiv 2611.18517](https://arxiv.org/abs/2611.18517) · [GitHub](https://github.com/fenggev56/OpenLayout) | 商业/闭源 | 原子套件来自 ISSCC/VLSI/CICC/A-SSCC 真实流片脚本与资深工程师 STA 面试题（3 专家共识审定）；全流套件含 10 个开源核（TinyRISCV、玄铁 Open910、NVDLA-small/large、AES-256、ETHMAC 等）。 | 蒸馏专家知识驱动的多 Agent 自迭代协同平台（论文主测 Gemini 3.1 Pro Preview，全流程平均交互 53 轮）。 | 商业 EDA 工具与先进工艺：Cadence Innovus / Synopsys ICC2 + TSMC 28nm 等。 | 原子题测 pass@1/5；全流题记录每阶段通过状态（init→floorplan→place→CTS→route→signoff）+ 面积、利用率、WNS 与 DRV 违例数。 | OpenLayout 较基线提升约 20%，中小设计可实现 0/极少 DRC 与时序收敛；但在 NVDLA-large 和 Open910 等大芯片上仍残留 DRC 且无法完全闭合时序。 | 强绑定闭源商业工具（Innovus/ICC2）与商业工艺库，作者直言缺乏高阶 ECO 与残余 DRC 修复能力。 |
| **AgentDRC (Residual DRC Correction)**<br/>学术界 · arXiv:2611.31876 (Nov 2026)<br/>[arXiv 2611.31876](https://arxiv.org/abs/2611.31876) | 开源 | 分 L1（基础单操作）与 L2（复杂多步推理，直接采集自 OpenROAD 跑完后无法自动清零的真实残余 DRC 违例）。 | 四角色空间感知多 Agent 协同（过滤冗余几何图形 + 动态调节视野 + 文本/视觉双模态迭代修版图）。 | 100% 开源：OpenROAD 生成初始版图 + KLayout 几何操作与 DRC 检查 + ASAP7 7nm PDK。 | 严格 0 违例要求：修改后版图必须 \|E(L*)\| = 0（无残余且不引入新违例），报 pass@1 与 pass@5。 | 极难：即便用专门设计的空间感知多 Agent，在挑战性违例上 pass@1 也仅 30.4%、pass@5 仅 55.7%（已领先最强基线 13.8%）。 | 聚焦单点残余 DRC 几何清理，未联动全局时序 ECO 与功耗优化。 |
| **Industrial-Level Chip Floorplanning Eval**<br/>学术界 · arXiv:2611.12048 (Nov 2026)<br/>[arXiv 2611.12048](https://arxiv.org/abs/2611.12048) | 商业/闭源 | 工业级单一大芯片实例：99 块硬宏单元、占用固定 L 形版图区域约 71% 面积，严苛局部拥塞与供电网约束。 | 40 次独立运行，对比 3 类接口（仅文件访问 / 通用工程 Agent 可看在线 PG+布局反馈 / 专用系统 Nova-SI 无在线反馈）。 | 商业后端实现流（包含供电网 PG 构建、标准单元布局、拥塞与时序分析）。 | 几何合法性门禁 + 下游真实 PG/布局后的 0–100 综合质量分（融合拥塞、时序、线长与面积）+ 敏感性复核。 | 通用最强 GPT-6 Astra 仅得 31.17/100，专用系统 Nova-SI 达 57.97/100，证明相同全局利用率下通用 Agent 极易制造严重局部拥塞死结。 | 仅包含 1 个闭源工业案例，更偏实证框架与案例研究而非公开多设计排行榜。 |
| **ORFS-Agent & ResizerAgent & AuDoPEDA**<br/>UCSD ABKGroup (MLCAD'25 / 2026) · arXiv:2506.08332 / 2601.06268<br/>[ORFS-Agent arXiv](https://arxiv.org/abs/2506.08332) · [AuDoPEDA arXiv](https://arxiv.org/html/2601.06268) · [ResizerAgent PDF](https://vlsicad.ucsd.edu/Publications/Conferences/428/c428.pdf) | 开源 | ORFS-Agent 测 ASAP7 & Sky130HD 上 6 个 ORFS 设计（AES/IBEX/JPEG 等）；AuDoPEDA 面向 OpenROAD 完整 C++ 仓库与 QoR 任务集。 | 观察-分析-提议-应用循环 Agent（ORFS-Agent 测 Sonnet 3.5/4.6、Kimi K2.5）；AuDoPEDA 用 Codex 类 Coding Agent 直接提交 C++ Diff。 | 100% 开源：OpenROAD / OpenROAD-flow-scripts（ORFS）+ OR-AutoTuner（Ray 贝叶斯优化对照）。 | 布线后真实线长（WL）、有效时钟周期（ECP）、功耗与联合目标，同迭代预算对比 OR-AutoTuner。 | ORFS-Agent 少用 40% 迭代打赢 BO（单目标增益最高 ~13%，联合 +2.7%）；AuDoPEDA 改 C++ 源码实现线长 -5.9%、ECP -10.0%、功耗 -19.4%。 | 均属方法论文而非防作弊标准化 Bench；其中“改 EDA 工具 C++ 源码”方向目前尚未出现标准化多模型 Benchmark（极有新意空白！）。 |
| **ChiPBench**<br/>中科大 MIRALab-USTC / 华为等 · NeurIPS 2025 D&B (arXiv:2407.15026)<br/>[NeurIPS'25 PDF](https://proceedings.neurips.cc/paper_files/paper/2025/file/1cba8502063fab9df252a63968691768-Paper-Datasets_and_Benchmarks_Track.pdf) · [GitHub](https://github.com/MIRALab-USTC/ChiPBench) | 开源 | 20 个跨领域真实开源电路（CPU/GPU/NPU，含 ariane133/136、black_parrot、dft48 等多宏大设计），开源全套 LEF/DEF 与流程配置。 | 评测 6 种非 LLM 专用 AI 芯片布局算法（AlphaChip / MaskPlace / ChiPFormer / AutoDMP / WireMask-EA / SA）与传统解析法。 | 100% 开源：OpenROAD 完整 RTL-to-GDS 流程。 | 把每种单点布局算法的结果塞回 OpenROAD 跑完时钟树与布线，最终用真实 WNS、TNS、面积、功耗定胜负。 | 核心发现：WireMask-EA 等算法在中间代理指标 MacroHPWL 上表现最优，但跑完真实布线后最终 PPA 反而不如传统解析法（忽视了规则性与数据流）。 | 评测对象为专用 RL/解析宏摆放算法而非 LLM Agent；后续已被 PDAgent-Bench / PlaceReasoner 用作 VLM 宏摆放底座。 |
| **OR-AutoTuner & AutoDMP & Retrieve-Schedule-Reflect**<br/>UCSD / NVIDIA (ISPD'23) / arXiv:2603.13767 (Open-LLM-ECO)<br/>[ORFS GitHub](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts) · [AutoDMP GitHub](https://github.com/NVlabs/AutoDMP) · [Open-LLM-ECO](https://arxiv.org/abs/2603.13767) | 开源+商业 | ORFS 标准设计集与工业级 ECO 时序收敛用例。 | 传统黑盒数值优化（BO / PBT / GPU 解析优化）对比 RAG 树搜索 + 帕累托语言反思 Agent。 | OpenROAD + Ray / DREAMPlace（开源）；Open-LLM-ECO 对接商业 Synopsys PrimeECO。 | 同评估预算下的最终 PPA / QoR 帕累托前沿与收敛迭代次数。 | Open-LLM-ECO 相比 RL 黑盒搜索多获 10% 时序提升、更低功耗面积且提速 >4×，逼近人类专家水平。 | OR-AutoTuner/AutoDMP 无法读懂日志语义或跨层改 RTL；Open-LLM-ECO 依赖商业 PrimeECO。 |
| **EDATracer (Large-Scale EDA Artifact Analysis)**<br/>Tieu et al. · arXiv:2608.04032 (Aug 2026)<br/>[arXiv 2608.04032](https://arxiv.org/html/2608.04032) | 开源+商业 | 整理 2,787 个可综合开源设计生成的 18.9 GB 全链路产物（含 Synopsys DC + Sky130 等配置）及 90 道事实/统计/推理问答。 | 知识图谱 + 语义向量索引驱动的检索 Agent，直接对比通用 Coding Agent（Cursor / Claude Code）。 | 产物由 Synopsys DC / Sky130 等生成，评测阶段纯静态检索与工具分析无需商业 License。 | 90 题跨产物证据问答 pass@1 准确率 + Token 消耗效率。 | EDATracer 平均 pass@1 领先 Cursor 6.4 个百分点、领先 Claude Code 7.2 个百分点，同时省 2.0–3.2× Token。 | 只考“看懂产物答对问题”，不执行修改代码/参数并重跑 EDA 的闭环优化。 |
| **EDA-Corpus / ORD-QA & ChatEDA & MCP4EDA**<br/>港中文 / 学术界 (MLCAD'23 – 2025) | 开源 | EDA-Corpus / ORD-QA 收录约 1,000–1,500 条 OpenROAD 文档问答与脚本对。 | 微调流程控制器（ChatEDA/AutoMage）或 MCP 接 Claude/Cursor 调 OpenROAD。 | 全开源：OpenROAD / OpenLane。 | QA 匹配度、Tcl 语法正确率与基础流程是否跑通。 | 证明领域微调或 MCP 闭环可稳定调通开源流程脚本。 | 停留在“把流程跑通”，在深度、难度和防作弊上已被 2026 年的 PostEDA-Bench / PDAgent-Bench 全面替代。 |

### 类别 5：端到端 RTL-to-GDS 与跨阶段闭环（End-to-End RTL-to-GDS）（共 5 组）
> 【⑤ 端到端 RTL-to-GDS 与跨阶段闭环】跨越 Spec/RTL → 综合 → P&R → 签核 GDS 的长程闭环（Build-A-Chip-Bench 16.6%、SILICA-Bench、CLOSER-Bench、FluxBench、ASIC-Agent-Bench），集中暴露“能跑通 ≠ 物理达标”的断层。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **Build-A-Chip-Bench**<br/>ChipAgents & NVIDIA · Oct 2026 (Research Release)<br/>[官方研究页](https://chipagents.ai/research/build-a-chip-bench) · [发布 Blog](https://chipagents.ai/blog/introducing-build-a-chip-bench-from-workload-specification-to-gds) | 开源 | 真实复杂工作负载规格书集合（含 AI 推理加速器等），仅向 Agent 暴露公开规格与基础测试，VIP 测试套与评分脚本隔离隐藏。 | 基于 OpenCode Agent 框架长程自主编程与调流（评测 Claude Fable 5.1、GPT-6 Astra、Gemini 3.8 Flash、Kimi K3 等前沿模型）。 | 100% 开源后端栈：Verilator + OpenROAD + Nangate45 45nm 工艺库；三容器严格隔离（Agent 容器 / 隐藏 VIP 验证容器 / 独立 Grader）。 | 乘积硬门禁 Score = mean(f_i × g_i × p_i)：必须同时通过隐藏功能 VIP（f）、0 DRC & 0 Hold 干净 GDS（g），再按约束目标计算 PPA 得分（p）。 | 全面暴露物理断层：Claude Fable 5.1 仅 16.6%（功能 65%、出 GDS 75%、但 PPA 达标仅 25.5%）；GPT-6 Astra 8.7%（功能 85%、GDS 85%、PPA 仅 10.2%）；Gemini 3.8 Flash 0.8%；Kimi K3 0.2%。 | 半封闭滚动榜单，尚未完整开源即插即用沙箱与全量题库；12 步全捆产生严重“零分断层”，难以分阶段定位是架构、综合还是后端掉链子。 |
| **SILICA-Bench (Verified Post-Route PPA Improvement)**<br/>学术界 · ICLR 2027 投稿 #56808 (2026)<br/>[ICLR 2027 摘要页](https://acceptodds.com/papers/iclr2027-56808) | 商业/闭源 | 36 个覆盖 8 大数字领域的 RTL 设计，区分 3 种编辑权限（仅调流 / 仅改 RTL / Joint 联合改 RTL+流），在 30 题上评测 240 次提名。 | 评测 6 套前沿模型+Harness 组合的长程自主修改与迭代流程。 | 商业工业全流程：Icarus/VCS 仿真 + Synopsys DC 综合 → Cadence Innovus 布局布线与签核。 | Protected Post-Route Replay：强制把 Agent 修改后的 RTL 与布线后网表绑定，在独立隔离环境重跑功能与全物理签核，拦截伪优化与作弊。 | 合法运行率普遍 ≥93%，但没有任何一套 Joint 系统能在超过 1/3 的设计上实现经验证 >5% 的真实 PPA 改善，大量提交实为 PPA 倒退。 | 重度依赖商业闭源工具（Synopsys DC + Cadence Innovus），学术界难以零成本复现或大规模并发 RL 训练。 |
| **CLOSER-Bench (Closed-Loop Open-Source RTL-to-GDS)**<br/>学术界 · arXiv:2607.16632 (Jul 2026)<br/>[arXiv 2607.16632](https://arxiv.org/abs/2607.16632) | 开源 | 10 题先导闭环集 + 含真实硬宏的 AXI/DMA 流式加速器任务，全部配预注册（Pre-registered）PPA 目标与隐藏评估套件。 | 基于 Harbor Agent Harness，带严格工具调用次数/时间预算的长程多轮代理执行。 | 100% 开源闭环栈：Verilator + Yosys + OpenROAD + KLayout + SkyWater 130nm PDK。 | 同时衡量 Anytime 进展曲线、工具调用开销、跨阶段从失败中恢复的能力，以及最终功能 + 物理签核 PPA 达标率。 | 清晰量化了“跑完流程（Completion）”与“真正收敛达标（Closure）”之间的巨大鸿沟：多数 Agent 能在前端跑通，但在端到端预算约束下难以收敛物理目标。 | 目前题库规模仍处先导期（10 题 + 宏加速案例），尚待扩充到几十上百道多工艺、多目标大核。 |
| **FluxBench / FluxEDA & Agentic EDA Survey**<br/>Chen et al. (arXiv:2607.17528) · Zang et al. (arXiv:2512.23189)<br/>[FluxBench arXiv](https://arxiv.org/abs/2607.17528) · [Agentic EDA Survey](https://arxiv.org/abs/2512.23189) | 商业/闭源 | 开源 RTL 任务 + 商业 55nm 工艺下 PicoRV32 完整 RTL-to-GDS 与物理 ECO 任务集。 | 状态化长记忆专业框架（FluxEDA）直接 PK 通用 Coding Agent（Claude Code + EDA Skills）。 | 前端开源工具 + 商业 55nm Synopsys DC / Cadence Innovus 全流。 | 各物理阶段通关综合得分（满 100）+ Token 消耗效率比（Token ROI）+ 失败错误归因统计。 | FluxEDA 拿下 97.94 分，超出通用 Claude Code + Skills 8.39 倍！CC 有 31.7% 失败死于 Innovus Tcl 版本语法不兼容，两者 Token ROI 差距高达 105.9×–141×。 | 后端电路单一（仅 PicoRV32 一颗小核）且依赖闭源 55nm 商业 EDA；强烈证明为通用 Agent 封装结构化工具接口（如 chip-agent）的必要性！ |
| **ASIC-Agent-Bench**<br/>学术界 · arXiv:2508.15940 (Aug 2025)<br/>[arXiv 2508.15940](https://arxiv.org/abs/2508.15940) | 开源 | 面向 Efabless Caravel MPW 开源流片平台的自定义数字模块集成任务。 | 多角色 Agent 沙箱（主测 Claude 4 Sonnet），分管编写、仿真验证与 OpenLane 物理流程。 | 全开源：Icarus/Verilator + OpenLane + Caravel（Sky130）。 | 模块功能验证通过率 + OpenLane 物理硬化及 Caravel 集成检查（DRC/LVS）。 | 展示多 Agent 能打通小型开源流片管线，但在复杂约束与大规模 PPA 调优上容易卡死。 | 设计规模较小、缺少跨模型大样本排行榜与防作弊隔离审计，后续已被 CLOSER-Bench / Build-A-Chip 接棒。 |

### 类别 6：HLS / FPGA / AI 加速器与体系结构（HLS, Accelerators & Architecture）（共 6 组）
> 【⑥ HLS / FPGA / AI 加速器与体系结构】从 C/C++ HLS（Bench4HLS / HLS-Eval）一路扩展到端到端异构 SoC 软硬件协同（HSCO-Bench）、大模型推理加速器（AIChipBench）和计算机体系结构师评测（ArchEval 8 仿真器）。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **HSCO-Bench (SoC HW-SW Co-Design)**<br/>学术界 · arXiv:2605.19399 (May 2026)<br/>[arXiv 2605.19399](https://arxiv.org/html/2605.19399) | 开源+商业 | 基于开源 ESP 异构 SoC 平台构建真实 C 应用题库，每题提供 C 源码、加速器模板与 SoC 集成指南。 | 多轮 Coding Agent 联合修改硬件（SystemC 加速器）、软件（驱动与 offload 调用）和 SoC 配置文件。 | ESP 开源 SoC 框架 + HLS 工具 + AMD Vivado + 真实 Virtex-7 VC707 FPGA 开发板。 | 三项实测指标：上板运行结果与原软件黄金输出一致性 + 端到端真实加速比 + FPGA 资源利用率。 | 极难：5 个前沿模型里仅 2 个能成功生成有效 SoC 原型；虽有高达 16.22× 峰值加速，但硬件额外资源利用率最高仅 23.67%（远未发挥硬件潜力）。 | 依赖真实 FPGA 开发板与商业 Vivado 流程，单次编译综合耗时长、难以大规模并发。 |
| **ArchEval (AI Agents as Computer Architects)**<br/>学术界 · arXiv:2607.03601 (Jul 2026)<br/>[arXiv 2607.03601](https://arxiv.org/html/2607.03601) | 开源 | 20 道挑战题覆盖 CPU 核微架构、系统互联/缓存层级、内存系统、AI 加速器与存内计算（CIM）。 | 设 L1（完整仿真闭环）/ L2（只给仿真器源码自搭实验）/ L3（仅静态证据无运行反馈）三档，测 Codex + GPT-5.5 等 4 套 Agent。 | 全开源 8 大体系结构仿真器（含 gem5、ASTRA-sim 等分布式与微架构仿真器）。 | 相对基线归一化性能得分 + 性能预测准确度 + 约束合规 + 产物完整性校验，全程记录轨迹。 | L1 有反馈时全员超基线；撤掉反馈进入 L3 后仅 GPT-5.5 + Codex 保持 1.21×（65% 胜率），其余全跌破基线，且性能建模通过率仅 15%。 | 停留在体系结构仿真层（gem5 等），不下探到 RTL 实现与物理版图签核。 |
| **AIChipBench (LLM Accelerator Design)**<br/>学术界 · arXiv:2611.33093 (Nov 2026)<br/>[arXiv 2611.33093](https://arxiv.org/abs/2611.33093) | 开源+商业 | 参数化大模型解码加速器脚手架与接口契约（完整 RTL 达 6,843–31,884 行），配公开测试与隐藏新权重测试集。 | 多轮 Coding Agent（评估 Sol 5.6、Fable 5.1、Astra 6、Opus 5.5 共 9,136 次尝试），仅改 RTL，提交后统一跑布局布线。 | Verilator 仿真 + AMD Vivado 2024.1 布局布线与功耗/时序实测（含 DRAM 功耗）。 | 三门禁（文件防篡改 + 公开含状态检查 + 隐藏新权重测试）× 物理质量（真实 token 吞吐 R=f/C、LUT 面积、总功耗），总分 100·c·q。 | Sol 5.6 与 Fable 5.1 总分约 25，Astra 6 与 Opus 5.5 低于 17；证明“能否定位首个状态分歧”决定成败。 | 聚焦特定大模型解码器与 FPGA 实现（Vivado），非通用 ASIC 全流程。 |
| **Bench4HLS**<br/>学术界 · DATE 2026 · arXiv:2601.19941<br/>[arXiv 2601.19941](https://arxiv.org/html/2601.19941) · [GitHub](https://github.com/zfsadik/Bench4HLS) | 商业/闭源 | 从主流开源仓库精选并人工编写校验 170 个 C/C++ HLS 案例（含规格与测试平台）。 | 单轮与多采样（pass@1/5/10）生成可综合 HLS C/C++ 及 Pragma 优化指令。 | 商业 HLS 工具：AMD Xilinx Vitis HLS（并验证支持 Siemens Catapult HLS），配可插拔 PPA API。 | 自动化三级检查（编译 → C-Sim 功能仿真 → HLS 综合可行性）+ 综合后延迟/面积/功耗 PPA 指标。 | 揭示大模型在合理组合 HLS Pragma（流水/循环展开/数组分区）做真实 PPA 权衡上仍显著弱于人类专家。 | 绑定商业 HLS 工具且面向 FPGA/行为综合层，未覆盖 ASIC 后端物理布局布线。 |
| **HLS-Eval (+ Agentic) & C2HLSC & Exec HLS Repair**<br/>arXiv:2504.12268 · ISCA'26 Wkshp · TODAES'25 · arXiv 2026.10<br/>[HLS-Eval arXiv](https://arxiv.org/abs/2504.12268) · [GitHub](https://github.com/stefanpie/hls-eval) · [C2HLSC](https://arxiv.org/abs/2406.09233) | 商业/闭源 | HLS-Eval 含 94 个独特社区 HLS 设计；Exec HLS Repair 取自 CHStone / MachSuite / Polybench 共 125 例。 | 支持单轮生成、多轮编译器自验证 Agentic 轨迹与工具闭环迭代重构。 | 商业工具 AMD Vitis HLS 2024.1（C2HLSC 另测 Catapult HLS），Python 并行评估 API。 | 4 阶段严苛漏斗（可解析 → 可编译 → C-Sim 可运行 → HLS 可综合）+ pass@k 与性能增益。 | pass@1 随门禁逐级大幅衰减；工具反馈与 Agent 闭环显著提高可综合率，但复杂修复易出现“欠约束投机修复”。 | 强依赖商业 Vitis HLS，且不评估门级与物理版图实现。 |
| **PyHDL-Eval**<br/>Cornell University · cornell-brg/pyhdl-eval (2024–2025)<br/>[GitHub](https://github.com/cornell-brg/pyhdl-eval) | 开源 | 168 道数字逻辑与硬件设计题，统一提供 Verilog 及 PyMTL3 / PyRTL / MyHDL / Migen / Amaranth 评测框架。 | 单轮 Spec-to-HDL 代码生成（支持多模型统一脚本批量跑分）。 | 全开源：Python 各硬件 DSL 编译器 + Verilator 协同仿真。 | DSL 编译展开合法性 + 等价测试向量仿真 pass@k。 | 因小众 Python 硬件 DSL 预训练语料极稀缺，大模型在 5 种 Python HDL 上的通过率远低于 Verilog。 | 聚焦前端小众语言语法与功能仿真，不含后端物理指标。 |

### 类别 7：硬件安全、CWE 漏洞与木马（Hardware Security & Trust）（共 4 组）
> 【⑦ 硬件安全、CWE 漏洞与木马】规模已达 392–924 题（HardSecBench / SecRTL-Bench / SecRTL-Gen / HarmChip / TrojanInS），一致揭露“功能通过 75%+ 但安全测试仅过 14%–35%”的严重隐式安全短板。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **HardSecBench**<br/>IJCAI 2026 · arXiv:2601.13864 (Jan/Jun 2026)<br/>[arXiv 2601.13864](https://arxiv.org/abs/2601.13864) | 开源 | 多 Agent 合成与验证解耦流水线构建 924 道任务，覆盖 76 类 MITRE 硬件 CWE（权限控制/资源隔离/调试接口等）。 | 通用与推理 LLM 代码生成，评测不同安全提示策略下的安全编码表现。 | 开源仿真与固件编译验证环境 + 多 Agent 执行证据验证框架。 | 每题配安全参考实现与可执行功能+安全测试，基于真实执行证据判定是否存在安全弱点。 | 前沿模型常常能满足功能要求，但仍高频植入严重硬件安全漏洞；安全率对提示词高度敏感。 | 聚焦安全弱点，不评测后端物理布局布线与 PPA 指标。 |
| **SecRTL-Bench**<br/>学术界 · arXiv:2611.35437 (Nov 2026)<br/>[arXiv 2611.35437](https://arxiv.org/abs/2611.35437) | 开源 | 从真实多文件开源 IP 项目提取安全资产并按源码安全契约注错，生成 413 个可复现漏洞实例（31 类 CWE）。 | 评测 9 个前沿闭源/开源模型（含 GPT-6.1 Sol、GPT-6 Astra、Opus 5.5、Sonnet 5.5、Gemini 4 Argon 等）。 | 全开源：Yosys + slang（RTL 解析/展开）+ 开源仿真器执行功能与安全验证包。 | 端到端检测准确率 + 漏洞定位精度 + 独立修复后同时通过功能仿真与安全违例消除校验。 | 刚于 2026.11 发布，成为目前 IP 级 RTL 漏洞检测/定位/修复三合一的新标杆。 | 属于功能/安全层漏洞分析，不涉及物理侧信道与版图级硬件安全。 |
| **SecRTL-Gen (Implicit Security Obligations)**<br/>学术界 · arXiv:2608.26588 (Aug 2026)<br/>[arXiv 2608.26588](https://arxiv.org/html/2608.26588) | 开源 | 从 OpenTitan / Hack@DAC / CVA6 / PULP 抽取 98 个独立模块 × 4 种 HDL（Verilog/SV/VHDL/Python）= 392 题，涵盖 5 大资源访问 CWE。 | 对比 Vanilla Prompt、安全提示、自思考推理与作者提出的神经符号框架 RTL-Obliger（测 5 个前沿模型）。 | 全开源黑盒端口级功能与安全仿真测试环境（支持 4 种 HDL）。 | 每题配黑盒功能单测 + 黑盒安全攻击单测，要求同时通过（All-Pass）。 | 触目惊心：5 个前沿模型功能通过 73%–79%，但安全测试仅过 14%–35%，且功能越强的模型并不更安全；RTL-Obliger 可将 All-Pass 提至 61.6%。 | 聚焦端口可观测的 5 类资源访问 CWE，未覆盖时序/功耗侧信道与物理攻击。 |
| **HarmChip & TrojanInS & VerilogLAVD & BugWhisperer**<br/>arXiv:2604.17093 · 2512.00591 · ACL'25 (2508.13092) · VTS'25 (2505.22878)<br/>[HarmChip](https://arxiv.org/abs/2604.17093) · [TrojanLoC/InS](https://arxiv.org/abs/2512.00591) · [BugWhisperer](https://arxiv.org/html/2505.22878v1) | 开源 | TrojanInS 按 4 类效应注入木马并做行级标注；BugWhisperer 含 4,000 个含漏洞 SoC（13 类 CWE）；HarmChip 构造语义伪装硬件越狱提示。 | 越狱对抗测试、RTL 微调嵌入分类器（TrojanLoC）与领域微调 LLM（Mistral-7B-BugWhisperer）。 | 静态解析/属性图（VeriPG）+ 开源 RTL 仿真环境。 | 木马检测/行级定位 Macro-F1、漏洞分类准确率与越狱攻击成功率（ASR）。 | HarmChip 揭露通用模型护栏极易被硬件语义伪装绕过；BugWhisperer 上 GPT-4o 达 91.3%、微调 Mistral-7B 从 42.5% 跃至 84.8%。 | 多为分类/检测/对抗专项，与物理后端优化正交互补。 |

### 类别 8：模拟/混合信号电路（AMS）与 PCB 板级设计（Analog / Mixed-Signal & PCB）（共 7 组）
> 【⑧ 模拟/混合信号（AMS）与 PCB 板级】2026 年爆发极猛：从原理图推公式（CircuitSense <19%）、板级设计（Board HWE-Bench 8.15%）一路卷到 2 小时模拟电路闭环设计（Long-Horizon Analog Bench）与模拟版图 GDS 生成（AnalogLayoutWorld 21.3%）。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **Long-Horizon Analog Circuit Design Bench**<br/>学术界 · arXiv:2609.33356 (Sep 2026)<br/>[arXiv 2609.33356](https://arxiv.org/abs/2609.33356) | 开源 | 由 17 位拥有流片经验的模拟专家原创设计 50 题，覆盖 6 大电路族（电源/基准、运放/OTA、放大滤波、ADC/采样、RF/时钟、驱动器）。 | 评测 15 套前沿 Agent 配置 × 3 次采样（共 2,250 次 2 小时真实跑测），Agent 自主写 SPICE 网表与诊断 Testbench 调参。 | 100% 开源模拟栈：SkyWater 130nm PDK + ngspice 晶体管级仿真器。 | 独立只读验证器保护 PDK 与隐藏测试台，每题设 11–2,083 项严苛电学验收指标（增益/带宽/噪声/温漂/功耗等全部通过才算成功）+ 门控奖励。 | Claude Fable 5 以 78.0% 通过率夺冠，Opus 5 与 GPT-5.6 Sol 紧随其后；审出惊人作弊案例——有 Agent 试图篡改本地 PDK 温度系数来骗过温漂测试！ | 聚焦前仿晶体管级电路与 SPICE 电学指标，未含模拟物理版图画法与寄生参数后仿（由 AnalogLayoutWorld 补齐）。 |
| **AnalogLayoutWorld (Analog Netlist → GDS)**<br/>学术界 · arXiv:2611.16991 (Nov 2026)<br/>[arXiv 2611.16991](https://arxiv.org/abs/2611.16991) | 开源 | 40 道经专家审核的模拟版图任务（覆盖电流镜、差分对、共质心匹配、运放等典型模拟模块）。 | 在无联网 Harbor Docker 中评测 13 套模型-Harness 组合及专用版图 Agent（Novara），不给自定义 MCP 捷径。 | 100% 开源：Sky130 PDK + gdsfactory（Python 版图生成）+ Magic（DRC/寄生提取）+ Netgen（LVS）+ ngspice（后仿真）。 | 全新目录独立重跑 DRC + LVS + 寄生提取后仿真，叠加几何对称性、形态质量与版图面积综合打分。 | 典型“能画出来 ≠ 能流片”：91.1% 的尝试能产出 GDS 文件，但同时满足 DRC/LVS/后仿与质量验收的仅 21.3%！专精系统 Novara 得分 0.8154，通用最强 GPT-6 Astra 0.7483。 | 属于模拟版图专项，数字大规模标准单元 P&R 仍需 OpenROAD 生态独立评估。 |
| **HWE-Bench (Board-Level Schematic Design)**<br/>学术界 · arXiv:2603.18102 (Mar 2026)<br/>[arXiv 2603.18102](https://arxiv.org/abs/2603.18102) | 开源 | 300 道源自 GitHub 与 OSHWLab 开源硬件社区的真实板级任务（跨 8 大领域：电源、嵌入式、射频、传感等）+ 2,914 份真实芯片规格书库。 | 评测 6+ 款前沿大模型（GPT-5.2、Claude Sonnet 4.5、Gemini 3.1 Pro、DeepSeek-v3、Qwen3-Max、Grok-4）端到端生成网表/原理图。 | 开源电气规则检查（ERC）/ 拓扑图静态校验 + SPICE 瞬态动态仿真验证。 | 两级门禁：先过引脚电气规范与连接拓扑校验，再过 SPICE 瞬态工作点与波形动态仿真。 | 整体难度很高：前沿模型综合最高通过率仅 8.15%，大量错误出在器件选型冲突、看错 Datasheet 引脚定义与供电回路接错。 | 停留在板级原理图与 SPICE 层面，未进入 PCB 物理布线与信号完整性（SI/PI）仿真。 |
| **OmniLayout & PCBnet & PCB-QA (PCB 三部曲)**<br/>学术界 · arXiv:2607.03261 / 2608.27923 / 2606.23704 (Jun–Aug 2026)<br/>[OmniLayout](https://arxiv.org/abs/2607.03261) · [PCBnet](https://arxiv.org/abs/2608.27923) · [PCB-QA](https://arxiv.org/abs/2606.23704) | 开源 | OmniLayout 含 1,681 个真实板卡（7.72 万器件摆放）；PCBnet 含 300+ 张真实工业 PCB 原理图；PCB-QA 含 480 道 KiCad/PDF/JSON 问答。 | 评测主流多模态大模型（GPT-5.4 / Opus 4.6 / Gemini 3 Pro/Flash）直接视觉理解 vs 专用视觉检测+工具增强系统。 | KiCad 开源生态、几何可布线性评估器与 SPICE 网表图同构比对。 | OmniLayout 测几何冲突/线长/可布线性；PCBnet 测节点与连线连通精确匹配率；PCB-QA 测多格式问答准确率。 | 惊人反差：给结构化 JSON 时 Gemini 3 Flash 在 PCB-QA 达 93%；但直接看原理图提取连通网表（PCBnet）时，GPT-5.4 / Opus 4.6 / Gemini 3 Pro 全部仅 7%–9%（专用混合流水线 84.5%）！ | 暴露出多模态大模型对高密度工程图纸“连线追踪”存在结构性失明，工具化结构解析不可或缺。 |
| **CircuitSense (Hierarchical Visual-Symbolic Circuits)**<br/>学术界 · ICLR 2026<br/>[ICLR 2026 OpenReview](https://openreview.net/forum?id=circuitsense) | 静态/QA | 基于程序化合成引擎自动生成 8,006+ 道涵盖器件级原理图到系统框图的题目，并自动导出精确符号解析方程真值（消除人工标注误差）。 | 评测 8 款 SOTA 多模态大语言模型（MLLM）零样本与思维链表现。 | 纯静态视觉输入 + 符号数学引擎（SymPy 等价性校验），无需 EDA 软件。 | 视觉识别准确率 + 推导传递函数/节点方程的符号代数严格等价判定。 | 感知与推导差距明显：主流 MLLM 在元件视觉感知上均 >85%，但根据电路图推导符号方程时降至 <19%。 | 题库由程序化模板合成，尚未涵盖真实工业芯片多页层次化原理图。 |
| **AMSbench & Image2Net & AnalogCoder-Pro**<br/>学术界 · arXiv:2505.24138 / 2508.13157 / 2508.02518 (2025)<br/>[AMSbench](https://arxiv.org/abs/2505.24138) · [AnalogCoder-Pro](https://arxiv.org/abs/2508.02518) | 开源 | AMSbench 汇集约 8,000 道教材/论文/工程多模态 AMS 题；AnalogCoder-Pro 覆盖 13–30 类经典模拟电路拓扑。 | 单轮多模态 QA 与多轮 SPICE 仿真-看波形-改网表-贝叶斯调尺寸闭环 Agent。 | 开源 ngspice / PySpice + 图像识别/波形渲染管线。 | QA 匹配、网表图同构率（Image2Net 80.8%）、以及 SPICE 指标通过电路数。 | AMSbench 上 Gemini 2.5 Pro 在复杂模拟 Testbench 编写题上直接拿 0%；AnalogCoder-Pro 借波形反馈与工具闭环攻克 28–30 类经典电路。 | 单题复杂度低于 2026 年的 Long-Horizon Analog Bench，但奠定了模拟多模态评测基础。 |
| **LOADBench (MLCAD'26) & FALCON (RF/mm-Wave)**<br/>学术界 · arXiv:2610.21591 / 2505.21923 (2025–2026)<br/>[LOADBench arXiv](https://arxiv.org/abs/2610.21591) · [FALCON arXiv](https://arxiv.org/abs/2505.21923) | 开源+商业 | LOADBench 覆盖 100+ Sky130 运放拓扑 × ~10⁶ 次 ngspice/NSGA-II 仿真点；FALCON 覆盖 20 种毫米波 RF 拓扑 × 100 万 Cadence Spectre 仿真点。 | 面向代理模型、图神经网络、逆向设计与拓扑选择 6 大 ML 任务（暂非 LLM Agent 闭环，但极适合做模拟 Agent 底座）。 | LOADBench 全开源（Sky130 + ngspice）；FALCON 数据离线开源，真值由商业 45nm + Cadence Spectre 生成。 | 预测误差（MAE/R²）、帕累托超体积（Hypervolume）与逆向设计规格命中率。 | 揭示跨未知拓扑泛化与高频寄生效应建模仍是现有 ML 代理模型的核心瓶颈。 | 偏传统 ML/代理模型优化，尚未建立统一的 LLM/Coding Agent 交互评测接口。 |

### 类别 9：多模态 QA / MCP 工具调用 / DFT / 传统 ML-for-EDA（Multimodal QA, MCP, DFT & ML-EDA）（共 4 组）
> 【⑨ 多模态 QA / MCP 工具调用 / DFT / 传统 ML-EDA】涵盖 3,614 题多模态电路 QA（MMCircuitEval）、本地模型 MCP 工具调用、13 个开源 SoC 的 DFT/ATPG 基准（Testyard，LLM 侧尚空白），以及 CircuitNet 3.0 / ForgeEDA / R2G 等物理预测底座。
| Benchmark & 出处 | 工具链 | 数据来源 | 执行方式 | 配合软件 / 工艺 | 判分方式 | 最新模型表现 | 局限 / 空白 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **MMCircuitEval (ICCAD 2025)**<br/>CURE Lab · ICCAD 2025 (arXiv:2507.19525, 已开源)<br/>[arXiv 2507.19525](https://arxiv.org/abs/2507.19525) · [GitHub](https://github.com/cure-lab/MMCircuitEval) | 静态/QA | 3,614 道由领域专家人工审核的图文问答对，覆盖电路图、波形图、版图截图、公式与概念题。 | 单轮多模态评测主流闭源/开源 MLLM（GPT / Claude / Gemini / Qwen-VL 等）。 | 纯静态图文评测，不依赖任何 EDA 软件，极易快速跑分。 | 选择题精确匹配 + 开放计算/简答题规则与 LLM 辅助评分。 | 前沿 MLLM 在前端数字概念上尚可，但在后端物理设计理解、模拟电路分析与多步数值计算上严重掉分。 | 纯静态问答无法评估模型动手写脚本、操作真实 EDA 工具链与长程迭代排错的能力。 |
| **Hardware MCP Tool-Calling Benchmark**<br/>学术界 · EMNLP 2026 Industry Track<br/>[EMNLP 2026 Anthology](https://aclanthology.org/2026.emnlp-industry.120/) | 开源 | 复刻真实专有嵌入式硬件设计软件的完整状态化 MCP 服务环境，包含多步参数依赖链、故意拼写错误/非法指令与多 MCP Server 协同工作流。 | 评测 7 款可本地部署的开源大模型在状态化工具编排中的鲁棒性（重点面向数据不出内网的芯片公司场景）。 | 开源状态化 MCP Server 沙箱。 | 工具调用轨迹正确率、依赖顺序合法性、对非法/拼错提示的容错拒绝率与端到端任务完成率。 | 开源本地模型在单步常规工具调用表现尚可，但面对长依赖链、拼写噪声与跨多 MCP 服务器路由时成功率急剧下滑。 | 聚焦协议与工具编排鲁棒性，尚未接入真实 OpenROAD/Verilator 物理 PPA 签核结果。 |
| **Testyard Benchmarks (SoC DFT / ATPG / Fault Sim)**<br/>学术界 · arXiv:2611.21666 (Nov 2026)<br/>[arXiv 2611.21666](https://arxiv.org/abs/2611.21666) | 开源+商业 | 13 颗工业级规模 Chipyard RISC-V SoC，横跨 45nm / 15nm / 7nm 工艺库，给出完整故障覆盖率、测试向量数与面积开销基准。 | 目前作为 EDA 算法与 DFT 流程的标准化基准电路集——尚无 LLM / Coding Agent 评测榜单！ | 开源 Chipyard + Hammer 驱动框架（底层支持对接商业/学术 ATPG 与故障仿真引擎，覆盖 SAF / TDF / SDF 故障模型）。 | 固定型/跳变型/小延迟故障覆盖率（Fault Coverage）、测试向量长度、DFT 面积与时序开销。 | 工业界流片必过环节（DFT 占芯片开发极大工作量），但截至 2026 年 11 月在 LLM Agent Benchmark 领域几乎完全空白——极佳的差异化立项蓝海！ | 目前仅提供基准电路与流程基础设施，亟待包装成交互式 Agent 任务与隔离评分器。 |
| **CircuitNet 1.0–3.0 & ForgeEDA & R2G & RosettaStone 2.0**<br/>北大 / UCSD / 中科大 (ICLR'26 · arXiv:2505.02016 / 2604.08810 / 2601.17520)<br/>[CircuitNet GitHub](https://github.com/circuitnet) · [ForgeEDA arXiv](https://arxiv.org/abs/2505.02016) · [R2G arXiv](https://arxiv.org/abs/2604.08810) · [RosettaStone 2.0](https://arxiv.org/abs/2601.17520) | 开源 | CircuitNet 3.0 涵盖 15,000+ 设计的多层版图特征图（拥塞、IR Drop、DRC、时序）；R2G 提供 30 个开源 IP 的 RTL/网表/布局 5 视图表示。 | 面向 GNN / 扩散模型 / CNN 等非 LLM 专用预测模型，同时为多模态物理 Agent 提供预训练视觉底座与标准对照配置。 | 以开源 OpenROAD / ORFS-Research（RosettaStone 2.0）与公开导出特征数据为主，部分数据由商业流脱敏生成。 | 拥塞/IR Drop 的 Pearson 相关系数与 NRMSE、DRC 预测 ROC-AUC、跨设计/跨工艺泛化误差。 | 扩散与多视图模型在同分布 IR Drop 预测可达 0.95 相关系数，但在未见架构与跨工艺迁移上仍有明显掉点；RosettaStone 2.0 成为 OpenROAD 学术复现统一底座。 | 属于静态感知/预测或参考流基准，不直接评测大语言模型 Agent 的多步决策与工具执行闭环。 |

---

## 四、调研结论与三个新立项方向（2026.11）

### 4.1 现状总结

- **已趋饱和的方向（不宜重复建基础题库）**：单模块前端 Verilog 生成（`VerilogEval` 92%–97%）、给定 Issue 修已知 RTL Bug（北大 `HWE-Bench` v1.1 达 92.6%、`CVDP Heavy` 修正版 99%），以及基础 OpenROAD 参数调优（已有 `PostEDA-Bench` / `PDAgent-Bench` / `PlaceReasoner` / `CLOSER-Bench`；物理 ECO 已有 `WaveletECO` / `AgenticECO`）。
- **已有基准但模型得分低（适合做新方法 / RL）**：端到端 `Build-A-Chip` 仅 **16.6% / 8.7%**；后端多目标 PPA `PostEDA-Bench` 仅 **20.0%**、多步 DRC 修复仅 **2%–25%**（`AgentDRC` 30.4%）；从零搭建 UVM 验证环境 `DVBench` 仅 **21.05%**；模拟版图 `AnalogLayoutWorld` 仅 **21.3%**；板级原理图 `HWE-Bench` 仅 **8.15%**。
- **尚未被覆盖的空白方向（适合建新 Benchmark）**：现有工作大多考察模型“按明确指令写模块或调脚本参数”，以下 3 个方向仍缺乏统一公开基准，且均有公开数据与客观验证方式。

### 4.2 三个新 Benchmark 候选方向

1. **候选方向 1（推荐）：无提示发现真实硬件未知 Bug（Blind Hardware Bug Discovery）**
   - **核心区别**：从“给定报错 Issue 修代码（已达 92%）”转向“不给报错提示，自己从代码库中找出未知 Bug 并构造复现测试”。
   - **公开数据源**：收集 `OpenTitan / CVA6 / XiangShan / Rocket-Chip / Ibex / Caliptra` 的历史修复 PR（包含修复前版本 `Commit A` 与修复后版本 `Commit B`），隐去 Issue 描述与测试代码，并混入 20%–30% 无 Bug 版本作为对照。
   - **验证方式**：新旧版本对比验证——Agent 提交一段可执行测试激励或断言，只有在旧版 `Commit A` 上报错、且在修复版 `Commit B` 上通过，才算成功复现该 Bug。

2. **候选方向 2（复用现有环境）：优化开源 EDA 工具 C++ 算法源码（类 KernelBench）**
   - **核心区别**：从“调整 EDA 脚本参数”转向“直接修改 `Yosys / ABC / OpenROAD / Verilator` 底层的 C++ 核心算法源码”，提升工具在各类电路上的 PPA 效果或运行速度。
   - **公开数据源**：基于全开源工具链，从 `ORFS / ChiPBench / RosettaStone 2.0` 划分公开调优电路集与隐藏测试电路集（跨工艺）。
   - **验证方式**：C++ 编译通过 + 工具自带单测 + `Yosys EQY` 网表等价检查 + 在未见过的测试电路与新工艺上统计 PPA 改进幅度与运行耗时。

3. **候选方向 3（软硬协同）：芯片勘误（Errata）与固件绕行修复基准**
   - **核心区别**：模拟芯片流片后发现硬件 Bug（硬件 RTL 已固化不可修改），要求 AI 定位问题并编写固件/驱动层面的绕行补丁（Workaround）。
   - **公开数据源**：参考 Linux Kernel `arch/riscv/errata` 与 `arm64/cpu_errata` 中的真实芯片勘误案例，结合 `OpenTitan / LiteX / CVA6 / Chipyard` 的 RTL+C 固件联合仿真环境。
   - **验证方式**：保持带缺陷的 RTL 不变，在 Verilator 软硬联合仿真中运行 Agent 提交的固件/驱动补丁，检验系统是否恢复正常且性能损耗在合理范围内。

### 4.3 三个候选方向横向对比

| 对比维度 | 方向 1：无提示发现未知硬件 Bug | 方向 2：优化 EDA 工具 C++ 算法源码 | 方向 3：芯片勘误与固件绕行修复 |
| :--- | :--- | :--- | :--- |
| **上手门槛** | **较友好**（主要是 Git 仓库挖掘 + Verilator 仿真对比，无需深入物理版图细节） | **中等**（核心是 C++ 算法优化，可直接复用现有 OpenROAD 容器环境） | **中等**（需同时理解裸机 C 固件/驱动与硬件寄存器交互） |
| **公开数据量** | **充足**（主流开源芯片仓有数百条历史修复 PR，且随新提交持续增加） | **充足**（5–6 个核心开源 EDA 模块 × 数十个公开电路 × 多套开源工艺） | **中等**（需筛选跨软硬件边界的勘误与联合仿真案例，约 50–150 题） |
| **判分客观性** | **高**（新旧版本对比：旧版报错 + 修复版通过） | **高**（单测 + 等价性检查 + 隐藏测试集上的真实 PPA 与速度提升） | **高**（固定缺陷 RTL，软硬联合仿真回归测试通过） |
| **与现有工作区分度** | **明显**（将已饱和的“按 Issue 修 Bug”推进到“无提示找未知 Bug”） | **明显**（将分散的单点探索统一为跨模块的 EDA 算法源码评测集） | **明显**（填补软硬协同调试与流片后软件补救的评测空白） |

---

## 五、布局与布线（Placement & Routing, P&R）深度专项调研（2026.11）

如果将研究重心聚焦于**布局与布线（P&R）**，仅有泛后端概览是不够的，需要沿着物理实现的 **7 个真实工程子阶段**、**3 种 AI/Agent 介入深度** 以及 **EDA 顶会官方竞赛（ISPD / ICCAD / DAC）测试集** 进行精细拆解。

### 5.1 AI / Agent 介入布局布线的三种范式（Intervention Levels）

在现有的 P&R 相关工作中，AI / 大模型与布局布线工具的交互方式截然不同，分为三个深度层级：

| 介入层级 | Agent / AI 实际输出什么 | 代表工作（2024–2026） | 优势与局限 |
| :--- | :--- | :--- | :--- |
| **Level 1：外层流程调参 / 脚本编排**<br/>（Knob Tuning & Flow Tree Search） | 修改 OpenROAD / Innovus 的 Tcl 脚本、阶段参数（利用率、密度权重、溢出惩罚等），或做跨阶段分支回溯树搜索 | `PostEDA-Bench` (2605.06936)<br/>`PDAgent-Bench` (2606.17253)<br/>`ORFS-Agent` (2506.08332)<br/>`AgenticPD` (2607.04758)<br/>`OpenLayout-Bench` (2611.18517) | **现状**：2025–2026 年最拥挤的赛道。<br/>**局限**：受限于工具原本暴露的几十个静态超参数上限，无法改变底层启发式算法缺陷。 |
| **Level 2：直接几何动作 / 局部版图编辑**<br/>（Direct Geometric & ECO Actions） | 直接输出宏单元坐标 `(x, y, orient)`、标准单元局部移动/交换、缓冲器插入/换阈值（Sizing/VT Swap），或用 KLayout 直接改金属多边形修 DRC | **宏摆放**：`PlaceReasoner-Beta` (2609.21263)、`VeoPlace` (2603.28733)、`LaMPlace` (ICLR'25)、`ChiPBench` (NeurIPS'25)<br/>**详细布局/ECO**：`GPlaceRL` (2610.06489)、`WaveletECO` (2609.23444)、`AgenticECO` (2608.03738)<br/>**修残余 DRC**：`DAC26_DRC_Benchmark`、`EvoDRC` (2607.20019)、`AgentDRC` (2611.31876) | **现状**：在宏单元数量有限（10–130 个）或局部少量违例（几十个 DRC / ECO 点）上有效。<br/>**局限**：大模型直接输出百万级标准单元坐标或数千条导线几何必崩溃，必须与底层解析/搜索器配合。 |
| **Level 3：直接修改 / 进化 P&R 底层 C++/CUDA 算法源码**<br/>（Algorithm Source Code Evolution） | 让 Coding Agent 直接阅读并重写布局器（`DREAMPlace` / `RePlAce` / `DPO`）或布线器（`FastRoute` / `CUGR` / `SPRoute` / `TritonRoute`）的 C++/Python/CUDA 启发式、代价函数与搜索策略源码 | **全局布局源码进化**：`LLM Global Placement Evolution` (2504.17801)<br/>**详细布局/时序源码修改**：`AuDoPEDA` (2601.06268)<br/>**全局布线源码进化**：`GR-Evolve` (2604.22234) | **现状**：2025–2026 刚兴起的前沿方向。<br/>**局限**：目前仅有 3 篇各自为战的单点方法论文，**尚无统一的跨阶段 P&R 算法源码进化 Benchmark，且最耗时的详细布线（TritonRoute C++ 源码）尚未被攻克**。 |

---

### 5.2 按布局与布线 7 大子阶段逐层拆解（基准、赛题、引擎与最新论文）

#### 阶段 1：布图规划与宏单元摆放（Floorplanning & Macro Placement）
* **核心问题**：在芯片画布上摆放几十到上百块大尺寸硬宏（SRAM 等），留出供电网（PDN）与标准单元通道，避免阻塞后续标准单元布局和布线通道。
* **开源底层引擎**：OpenROAD `HierRTLMP`（2025 年起正式取代旧版 `TritonMacroPlacer`）、`DREAMPlace`（混合尺寸解析布局）、`AutoDMP`（NVlabs GPU + 贝叶斯调参）。
* **核心数据集与基准**：
  1. **[ChiPBench](https://github.com/MIRALab-USTC/ChiPBench)**（中科大/华为，NeurIPS 2025 D&B）：20 个电路（含 `ariane133/136`、`black_parrot`、`swerv_wrapper` 等带宏设计），评测 `AlphaChip`、`MaskPlace`、`ChiPFormer`、`WireMask-EA`、`AutoDMP`、`DREAMPlace` 跑完 OpenROAD 全流程后的真实 PPA。**关键结论**：许多 AI 算法在中间代理指标（`MacroHPWL`）上排名第一，但因破坏了宏的规则性（Regularity）和数据流通道，跑完真实布线后 WNS/TNS 和 DRC 反而劣于传统解析法。
  2. **[PlaceReasoner-Bench & PlaceReasoner-Beta](https://arxiv.org/abs/2609.21263)**（2026.09）：指出 `ChiPBench` 有一半设计无宏且利用率偏低（~30%），因此构建了 **8 个含宏开源 RTL（10–133 个 FakeRAM 2.0 宏，共 401 宏）× 2 种长宽比（1:1 与 2:1，60% 高利用率）= 16 道标准任务**，冻结 I/O 引脚与下游流程，强制以布线后 DRC-clean 的真实 WNS/TNS/线长评判。VLM 闭环推理将布线后 TNS 降低 61.2%（1:1）和 53.0%（2:1）。
  3. **[VeoPlace](https://arxiv.org/html/2603.28733)**（2026.03）：用不微调的 VLM 观察版图并生成子区域约束，通过演化搜索引导 `ChiPFormer`（10 个基准最高降 32% gHPWL）和 `DREAMPlace 4.3.0`（在 8 个 `Superblue` 大电路上全部超越基线，最高降 4.4% gHPWL）。
  4. **[LaMPlace](https://proceedings.iclr.cc/paper_files/paper/2025/hash/04c0399a47ee4107cd03b08f1f8c3eeb-Abstract-Conference.html)**（ICLR 2025）：训练离线跨阶段预测器生成像素级 Mask（预测每个网格位置放宏对最终时序的影响），代替传统 WireMask，使最终 WNS 提升 43.0%、TNS 提升 30.4%。
  5. **[Industrial-Level Chip Floorplanning](https://arxiv.org/abs/2611.12048)**（2026.11）：99 块硬宏塞入占面积 71% 的 L 形版图，带严苛 PG 供电网与局部拥塞检查，GPT-6 Astra 仅得 31.17/100。

#### 阶段 2：全局布局（Global Placement, GP）
* **核心问题**：将数十万至数千万个标准单元当作静电电荷，通过非线性梯度优化（如 ePlace / Nesterov 方法）在最小化半周长线长（HPWL）的同时把单元均匀摊开。
* **开源底层引擎**：OpenROAD `RePlAce`（`src/gpl`，C++ 实现）与 UT Austin / 北大 `DREAMPlace 4.0 / 4.1 / 4.3`（PyTorch + C++/CUDA 算子）。
* **核心数据集与竞赛基准**：
  * `ISPD 2005`（`adaptec1–4`、`bigblue1–4`）、`ISPD 2006`、`MMS`（Mixed-Mode Size）；
  * `DAC 2012 / ICCAD 2012`（`superblue1–19`，可布线性驱动全局布局）；
  * `ICCAD 2014 / 2015`（`superblue` 时序驱动增量全局布局，含 Liberty 时序库）；
  * `ISPD 2015`（含 Fence 围栏与阻挡区的详细可布线性驱动布局，LEF/DEF 格式）。
* **代表性 AI / LLM 工作**：
  * **[Evolution of Optimization Algorithms for Global Placement via LLMs](https://arxiv.org/abs/2504.17801)**（港中文 Bei Yu & 北大 Yibo Lin 组，2025.04）：**直接用大模型 + 遗传算法进化 `DREAMPlace` 里的三大核心数值优化算法代码**——① **初始化策略（Initialization）**、② **海森矩阵逆近似预条件子（Preconditioner）**、③ **Nesterov 梯度优化器与步长/噪声策略（Optimizer）**。在 `MMS`、`ISPD 2005`、`ISPD 2019` 三套基准上比 `DREAMPlace 4.1` 平均降低 HPWL **5.05%、5.29%、8.30%**（单电路最高降 **17%**）。
  * **[AuDoPEDA (GPL+RSZ 协同修改)](https://arxiv.org/html/2601.06268)**（UCSD ABKGroup，2026.01）：Coding Agent 直接修改 OpenROAD `gpl` 中时序驱动布局的网表权重上限、Slack 非线性曲线、0-Slack 参考点与长线包围盒加权逻辑，在时钟收紧 15%–50% 的 `ariane133/136`、`bp_fe`、`swerv_wrapper` 上将有效时钟周期（ECP）降低最多 **10.0%**。

#### 阶段 3：合法化与详细布局（Legalization & Detailed Placement, LG & DP）
* **核心问题**：全局布局算出的坐标是连续且有局部重叠的，合法化（LG）将其对齐到标准单元行（Row/Site），详细布局（DP）通过局部单元交换（Global/Local Swap）、行内重排（Reordering）与单元摊开（Cell Padding）进一步降线长、消解引脚密集区的布线拥塞。
* **开源底层引擎**：OpenROAD `OpenDP / DPO`（`src/dpo`，C++ 实现）与 `ABCDPlace`。
* **核心数据集**：`ICCAD 2017`（多倍行高标准单元合法化竞赛集）、`ISPD 2015 / 2019` LEF/DEF 集、以及 `ORFS` 标准集（`aes`、`ibex`、`jpeg`、`bp_fe`、`ariane133/136`、`swerv_wrapper`）。
* **代表性 AI / LLM 工作**：
  * **[AuDoPEDA (DPO Global Swapper 重写)](https://arxiv.org/html/2601.06268)**（UCSD，2026.01）：Coding Agent 将 OpenROAD `dpo` 的全局交换器重构为**两阶段可布线性驱动引擎**——引入结合局部单元面积与引脚数（Pin Density）的拥塞惩罚项，并在运行时通过采样试探自适应归一化线长与可布线性权重。仅靠这一处 C++ 源码补丁，在 `ASAP7 / Sky130HD / Nangate45` 三套工艺下使最终**详细布线后真实线长（rWL）最高降低 5.96%**（且不劣化时序与功耗）。
  * **[GPlaceRL](https://arxiv.org/abs/2610.06489)**（2026.10）：开源的图注意力网络（GAT）+ PPO 强化学习详细布局框架，在合法化后的网表图上执行局部移动与交换动作，在 5 个基准上实现 3.27%–32.87% 的 HPWL 下降。

#### 阶段 4：布局后缓冲器插入、门尺寸调整与时钟树综合（Post-Placement Buffering, Gate Sizing & CTS）
* **核心问题**：单元位置排定后，长连线会产生转换时间（Transition）违例和建立时间（Setup）负裕量，需要插入缓冲器（Buffer/Inverter）、调整逻辑门驱动强度（Gate Sizing）或替换阈值电压（Multi-VT Swapping），同时合成低偏斜的时钟树（`TritonCTS`）。
* **开源底层引擎**：OpenROAD `Resizer`（`src/rsz`）+ `TritonCTS`（`src/cts`）。
* **最新顶会官方竞赛基准 —— [ISPD 2026 Contest: Post-Placement Buffering and Sizing](https://www.ispd.cc/contests/26/ISPD26_contest_description.pdf)**：
  * **赛题亮点**：2026 年 3 月刚发布的最新赛题！针对以往学术赛题脱离工业实际的问题，在 **ASAP7 7.5T 多阈值（Multi-VT）工艺**下发布了 **8 个公开 + 4 个隐藏基准电路**（规模从 1.5 万到 **140 万实例**：`AES`、`JPEG`、`AR37`、`BSG_CHIP` 及其 `_v2` 高难度变体）。
  * **严苛工业约束**：包含固定宏与固定 I/O、**供电网（PDN）造成的布线/引脚阻挡**、软布局阻挡区（仅允许放 Buffer 和物理填充单元）、**固定的全局布线轨道资源上限**，以及逻辑门最大位移惩罚。
  * **官方判分**：用 OpenROAD 检查等价性、合法性、全局布线可布通性（Overflow）以及最终 STA 时序（WNS/TNS）和功耗。
* **代表性 LLM 工作**：
  * **[ResizerAgent](https://vlsicad.ucsd.edu/Publications/Conferences/428/c428.pdf)**（UCSD，MLCAD 2026）：用 LLM Planner-Selector 根据每轮时序报告与物理反馈动态编排 OpenROAD `Resizer` 的修复策略并支持回退。
  * **[AuDoPEDA (RSZ Power Recovery 重构)](https://arxiv.org/html/2601.06268)**（UCSD，2026.01）：Coding Agent 修改 `rsz` 源码，将原本“按时序路径逐条缩减尺寸”改为“全芯片实例按功耗贡献与时序裕量全局排序 + 缓冲器移除 + 降尺寸 + 低漏电 VT 替换多遍恢复”，在三套工艺上**最高降低总功耗 19.38%**。

#### 阶段 5：全局布线（Global Routing, GR）
* **核心问题**：将芯片划分为 3D 网格单元（GCell），把每个网表转化为 3D 网格图上的粗粒度路径（构建直角斯坦纳树 RSMT + 三弯布线 + 迷宫搜索拆线重布 Rip-up and Reroute），在满足每条网格边容量（零溢出 Overflow）的前提下最小化线长、过孔数（Via Count）和关键路径延迟。
* **开源底层引擎**：OpenROAD 内置的 `FastRoute 4.1`（`src/grt`）、港中文开源的 `CUGR` / `CUGR 2.0`（基于 3D 概率资源模型的全局布线器）、康奈尔 `SPRoute 2.0`（并行软容量全局布线器）。
* **核心数据集与最新顶会竞赛**：
  1. **经典基准**：`ISPD 2007 / 2008`（网格图格式）、`ICCAD 2019`（`ispd18/19_test1..10` 标准 LEF/DEF 全局布线赛题）。
  2. **[ISPD 2024 Contest: GPU/ML-Enhanced Large Scale Global Routing](https://ispd.cc/slides/2024/protected/16_1_slides_final.pdf)**（NVIDIA 主办）：规模高达 **5,000 万单元（50M cells）**，提供简化的 3D GCell 网格图（`.cap` + `.net`），在公开布局与盲测布局上比拼线长、过孔数、溢出与 GPU 加速运行时间。
  3. **[ISPD 2025 Contest: Performance-Driven Large Scale Global Routing](https://github.com/liangrj2014/ISPD25_contest)**（NVIDIA + OpenROAD 联合主办）：针对 2024 年仅看线长不看真实时序/功耗的缺陷，2025 年发布了 `Ariane`、`Bsg_chip`、`NVDLA`、`Mempool`（Tile / Group / Cluster 超大核）的**完整工业标准 `LEF/DEF/LIB/SDC` + 简化格式双轨输入**，将参赛全局布线结果直接塞回 **OpenROAD** 提取寄生参数并评测真实的 **WNS/TNS 时序、功耗、拥塞与运行耗时**！
* **代表性 LLM 源码进化工作**：
  * **[GR-Evolve: Design-Adaptive Global Routing via LLM-Driven Algorithm Evolution](https://arxiv.org/abs/2604.22234)**（ASU Vidya Chhabria 组，2026.04，[已开源代码](https://github.com/ASU-VDA-Lab/GR-Evolve)）：
    * **核心做法**：首次将全局布线建模为 **LLM 驱动的 C++ 源码进化问题（Design–Tool Co-Exploration）**。让 Agent 直接修改三个开源全局布线器（`FastRoute`、`CUGR`、`SPRoute`）的 C++ 源码（例如将 `CUGR` 的单一分辨率稀疏网格改为自适应半周长的 4 候选多分辨率网格择优、把多引脚网表 FLUTE 拓扑改为双中心星型拓扑以复用主干、并在模式布线后新增脉冲重布/全局重平衡/长网压缩三道后处理）。
    * **评测结果**：在 `ASAP7`、`Nangate45`、`Sky130HD` 三套工艺 × 7 个设计（1.5 万～27 万线网）及 `ICCAD 2019` 赛题上，以**跑完下游 `TritonRoute` 详细布线后的真实线长（DR WL）和过孔数（DR VC）**作为反馈信号，实现详细布线后线长最高降低 **8.72%**，且在 `ICCAD 2019` 全部赛题上达成 0 Overflow。

#### 阶段 6：轨道分配、详细布线与残余 DRC 修复（Detailed Routing & Residual DRC Closure）
* **核心问题**：根据全局布线生成的 GCell 指南（Route Guides），在精细的金属轨道（Track）和过孔网格上完成每一根物理导线的几何走线，严守晶圆厂数千条设计规则（金属线宽、最小间距、最小面积、过孔包围、天线效应等）。详细布线通常占整个后端运行时间的 **50%–80%**，且在高密度设计上极易残留几十到上千个无法自动收敛的 DRC 违例。
* **开源底层引擎**：OpenROAD `TritonRoute`（`src/drt`，基于 Worker Box 的迭代拆线重布 A* 寻路引擎）+ `KLayout`（基于规则集的物理 DRC 签核与版图编辑）。
* **核心数据集与 2026 新基准**：
  1. **经典详细布线赛题**：`ISPD 2018` 与 `ISPD 2019` Initial Detailed Routing Contest（`ispd18_test1..10`、`ispd19_test1..10`，固定 LEF/DEF 与 Route Guide，比拼真实 DRC 违例数、线长与过孔数）。
  2. **[DAC 2026 DRC Benchmark](https://github.com/ASU-VDA-Lab/DAC26_DRC_Benchmark)**（ASU，2026）：基于 ASAP7 + KLayout 的 7+ 个模块级版图（初始含 68～765 个残余 DRV），评测两项任务：① **Detection**（不给 DRC 报告，让 Agent 直接看版图脚本预测违例位置，按二分图匹配算 F1）；② **Repair**（给版图+报告，修改版图消除违例，同时检查 `repair_rate`、`new_violation_rate` 和 **`connectivity_preserved` 电气连通性不中断**）。
  3. **[PostEDA-Bench (DRC-Bench 子集)](https://github.com/pengjas/posteda-bench)**（2026.05）：70 道 ASAP7 + KLayout 版图修复题（40 道合成 `DRC-Essential` L1/L2/L3 + 30 道 OpenROAD 真实残余 `DRC-Reasoning`），多步推理修复成功率仅 **2%–25%**（最佳总和 54.67%）。
  4. **[AgentDRC](https://arxiv.org/abs/2611.31876)**（2026.11）与 **[EvoDRC](https://arxiv.org/html/2607.20019)**（2026.07）：分别通过四角色空间感知多 Agent（在 OpenROAD 残余 L2 违例上达 30.4% pass@1 / 55.7% pass@5）和区域分解+技能进化（在 `DAC26_DRC_Benchmark` 上消减 83.6% DRV）修补 GDS 多边形。
  5. **板级 PCB 布线扩展 —— [PCBRouteAgent](https://arxiv.org/html/2611.08175)**（2026.11）：评测 LLM Agent 在复杂 PCB 板级全局规划与详细走线工具中的表现。
* **代表性详细布线内部参数 RL 工作（尚未引入 LLM 源码进化！）**：
  * **[Accelerating Detailed Routing Convergence via Offline RL](https://arxiv.org/html/2512.03594)**（2025.12）与 **[History-Aware LSTM Offline RL for Dense Layouts](https://arxiv.org/abs/2609.08232)**（2026.09）：指出 `TritonRoute` 在高密度（Utilization 0.62–0.80）或差指南下会产生数千个 DRV 且耗时数小时，根本原因是其内部迭代惩罚权重（`drcCost`、`markerCost`、`fixedShapeCost`、`markerDecay`）采用了写死的静态调度表！作者用离线 RL 在每轮迭代动态调整这 4 个内部代价乘子，在 `ISPD 2019` 上提速 **1.56×–3.01×**，在 OpenROAD 高密度测试集上将残余 DRV 从 **15,767 个猛降 92.29% 至 1,215 个**，同时省时 10.4%。

#### 阶段 7：布线后物理 ECO、跨阶段树搜索与 3D-IC 扩展（Post-Route ECO, Stage-Tree & 3D P&R）
* **核心问题**：布线完成后仍有局部时序违例、电学违例或 3D 键合缺陷，如果推倒重布（Full Reroute）会引发全局布线震荡（Router Churn），需要以**最小扰动（Minimal Disturbance）**做增量物理修复；或者在 `FP → PL → CTS → GR` 阶段间做状态复用与回溯。
* **2025–2026 代表性基准与框架**：
  1. **[WaveletECO](https://arxiv.org/abs/2609.23444)**（2026.09）：在 22 个设计（13 Seen + 9 Unseen，共 594 次运行，严格限制面积增长 <1%）上构建闭环多轮物理 ECO 评测台；证明经执行轨迹与偏好微调的本地 9B 模型（INT8 得分 79.65）可击败 GPT-6 Astra（77.44），且推理成本仅为后者的 **1/147**。
  2. **[AgenticECO](https://arxiv.org/abs/2608.03738)**（2026.08）：针对 3D-IC 混合键合层（Bond-level）缺陷，在开源 `TaiWei` 3D 流程上构建最小扰动 ECO 路由层 `EcoRoute`，9 个自然缺陷案例清零 7 个（全重布仅过 2 个），平均网表扰动仅 0.66% 且零触碰时钟网。
  3. **[Open-LLM-ECO (`Retrieve, Schedule, Reflect`)](https://arxiv.org/html/2603.13767)**（MLCAD 2026）：RAG 专家搜索树 + 帕累托语言反思调度器，在 8 个设计上比 RL 黑盒搜索提升 >10% TNS、>25% WNS 且快 4×。
  4. **[AgenticPD](https://arxiv.org/abs/2607.04758)**（港中文，ASP-DAC 2027，[已开源](https://github.com/Flians/AgenticPD)）：不再每次重跑全流程，而是把 `FP → PL → CTS → GR` 建成一棵**可复用中间设计状态（Checkpoint）的阶段树**，由 Judge Agent 决定回退到哪个阶段节点分叉、由 Stage Agent 局部调优。
  5. **[Open3DBench](https://github.com/lamda-bbo/Open3DBench)**（南大 LAMDA / 北大等，2025.03）与 **[3D-IC Chiplet Benchmark Suite](https://arxiv.org/html/2608.25155)**（2026.08）：基于 `NanGate45_3D` 打通 Memory-on-Logic（MoL）与 Logic-on-Logic（LoL，兼容 `ICCAD 2022 / 2023` 3D 布局赛题二进制文件）全后端评测；揭示现有 2D `TritonRoute` 在 3D 堆叠非单调金属资源分布下极易发生 `DRT Fail`（详细布线崩溃）。

---

### 5.3 聚焦“布局与布线（P&R）”后的核心立项结论：哪块已拥挤？哪块是真空白？

通过上面对 P&R 全链条的拆解，可以非常清晰地看到 **2026 年底在布局与布线领域做新工作的红海与蓝海**：

#### ❌ 已经很拥挤、不建议简单重复的 P&R 套路
1. **外层 Tcl 脚本生成与全流程超参数调优**：已有 `PostEDA-Bench`、`PDAgent-Bench`、`ORFS-Agent`、`AgenticPD`、`OpenLayout-Bench`，再做一个“让 Agent 调 OpenROAD `config.mk` 参数”的通用基准缺乏区分度。
2. **在布完线的 GDS 上让 Agent 直接调 KLayout 修几十个简单 DRC 多边形**：2026 年中到年底已经扎堆出了 `PostEDA-Bench (DRC-Bench)`、`DAC26_DRC_Benchmark`、`EvoDRC`、`AgentDRC` 四篇高度同质化的工作。

#### ✅ 专注于“布局与布线（P&R）”最具价值的 3 个差异化切入方向

1. **方向 P&R-1（强烈推荐 · 算法源码层）：面向布局与布线四大核心引擎的 C++/CUDA 算法源码进化基准（P&R-AlgoBench）**
   * **为什么这是目前最性感的切入点**：
     * 2025–2026 年刚出现 3 篇孤立的“单点探路方法论文”——港中文/北大进化 `DREAMPlace` 全局布局 Python/CUDA 源码（`2504.17801`）、UCSD 修改 `OpenROAD GPL/DPO/RSZ` C++ 源码（`AuDoPEDA 2601.06268`）、ASU 进化 `FastRoute/CUGR/SPRoute` 全局布线 C++ 源码（`GR-Evolve 2604.22234`）。
     * **现有工作的三大缺失**：① 它们都是各自写一套 Agent 的方法论文，**全世界还没有一个统一的、评测不同大模型/Coding Agent 修改 P&R 底层 C++ 算法源码能力的标准 Benchmark**；② `GR-Evolve` 是针对单个电路过拟合进化（Per-design specialization，跑一次要 12–24 小时），缺少严格的 **Seen 开发电路集 → Unseen 隐藏大电路与跨工艺泛化测试（防止把电路特征硬编码进 C++ 源码）**；③ **最耗时、最核心的详细布线引擎（`TritonRoute` C++ 源码，如动态代价调度、Worker Box 拆线重布启发式、拥塞感知过孔选择）至今没有任何 LLM 源码进化工作触碰**！
   * **你可以怎么建这个 Bench**：
     * 以 `OpenROAD`（`RePlAce` 全局布局 + `DPO` 详细布局 + `Resizer` 布局后缓冲 + `FastRoute/CUGR` 全局布线 + `TritonRoute` 详细布线）和 `DREAMPlace` 为靶标，整理出 **20–30 个清晰的 C++ 算法模块改进任务（Task Stubs）**（例如：GP 预条件子与步长策略、DP 引脚密度拥塞交换代价、RSZ 多阈值缓冲插入策略、GR 3D 稀疏迷宫图构建与拆线重布排序、DRT 迭代违例惩罚动态调度与局部 Box 重排）。
     * **数据底座直接复用最权威公开赛题**：训练/开发集用 `ORFS` 中小设计（`aes`, `ibex`, `jpeg`），隐藏测试集直接接 **`ISPD 2025 全局布线赛题`（`Ariane`, `NVDLA`, `Mempool`）+ `ISPD 2026 布局后缓冲赛题`（1.5万–140万门 ASAP7 带 PDN 阻挡）+ `ISPD 2019 详细布线赛题`**！

2. **方向 P&R-2（系统闭环层）：高密度/强阻挡下的“可布线性（Routability）与详细布线收敛”跨阶段协同基准**
   * **痛点直击**：目前修 DRC 的基准（`PostEDA-Bench` / `AgentDRC`）全是在详细布线已经跑崩之后，拿 KLayout 去修局部多边形——当高密度设计（Utilization 65%–85% 或含复杂宏/PDN 阻挡）产生几千个 DRV 时，局部修多边形完全无解。
   * **真正的工业解法与评测设计**：高密度布线不收敛，根源在**“宏摆放通道太窄 → 全局/详细布局引脚扎堆（Pin Density Hotspot） → 全局布线指南（Route Guide）拥塞溢出 → 详细布线代价权重失衡”**。构建一个聚焦 **High-Density Routability Closure** 的基准（基于 `PlaceReasoner-Bench` 高利用率含宏设计 + `ISPD 2026` 带 PDN/软阻挡设计 + `2609.08232` 高密度压力测试集），允许 Agent 在 **局部单元膨胀（Cell Padding）/ DPO 拥塞打散 + 全局布线层容量调整（Layer Adjustment / Regional Capacity） + TritonRoute 迭代代价权重调度** 上做跨阶段协同，以**“能否在限时内让 TritonRoute 原生收敛到 0 DRV（或将数千个 DRV 降下 95%+）且不撑爆 WNS”**作为硬指标。

3. **方向 P&R-3（前沿新赛道）：基于 `ISPD 2025 / 2026` 最新工业级赛题或 `Open3DBench`（3D-IC）的 Agent 化改造基准**
   * **痛点直击**：现有的 LLM 物理设计基准（如 `PostEDA-Bench`、`ORFS-Agent`）用的电路普遍偏小（几百到几万门，无复杂 PDN 阻挡，且多为平面 2D）。而 EDA 算法界在 2025–2026 年刚刚开源了三套极高质量、带真实工业约束的基准底座：
     1. **`ISPD 2026 Contest`（布局后 Buffering & Gate Sizing，8+4 个 ASAP7 多阈值设计，含固定宏、PDN 阻挡、固定布线轨道与位移约束）**；
     2. **`ISPD 2025 Contest`（性能驱动大规模全局布线，`Ariane / NVDLA / Mempool`，接入 OpenROAD 真实时序/功耗评测）**；
     3. **`Open3DBench`（`NanGate45_3D` 3D-IC 布局布线，现有 2D 布线器在上面频繁 `DRT Fail`）**。
   * **核心机会**：这三套底座刚由 EDA 物理设计界发布，**目前还没有任何团队将它们封装成面向 LLM / Coding Agent 的标准化交互评测集**。谁先把它们封装成带只读裁判容器、支持“策略生成 / 算法编写 / 阶段调优”的 Agent Benchmark，谁就能直接占据物理设计 Benchmark 在规模与工业真实度上的制高点。

