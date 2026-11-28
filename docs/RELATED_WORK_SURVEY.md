# 芯片设计 AI Benchmark 学术级全景调研报告（2023–2026）

> **调研范围**：覆盖 2023–2026 年 NeurIPS / ICLR / DAC / ICCAD / IJCAI / ACL / VTS / TODAES / arXiv 共 **8 大类别、30+ 个核心 Benchmark 与代表性 Agent 评测工作**。  
> **核心用途**：作为 `ChipRSI-Bench` 冲击顶会论文（NeurIPS Datasets & Benchmarks / ICLR / DAC / ICCAD）的 Related Work 底稿，彻底摸清行业天花板、英伟达系列基准质量、直接竞品（尤其是 `ORFS-Agent`、`SILICA-Bench`、`FluxBench`、`Build-A-Chip-Bench`）的精确优缺点，以及无可辩驳的学术立意（Research Gap）。

---

## 一、宏观视角：从 L2 辅助补全到 L3/L4 Agentic EDA

根据 2025–2026 最新权威综述 ***The Dawn of Agentic EDA: A Survey of Autonomous Digital Chip Design***（Zang et al., `arXiv:2512.23189`），芯片设计自动化正经历从 **L2（AI 辅助/单步补全与静态预测）** 向 **L3/L4（Agentic EDA：长程工具交互、状态跟踪、错误回溯与受约束神经符号优化）** 的历史性跃迁。这一演进也直接映射为芯片 AI Benchmark 的三代断层：

1. **第一代（2023–2024，前端单模块生成）**：`VerilogEval`、`RTLLM` —— 已完全饱和（94%–97%）。
2. **第二代（2025，复杂多文件、验证、HLS、安全与早期 PPA）**：`CVDP`、`TuRTLe`、`ChipBench`、`RealBench`、`CorrectBench`、`AssertLLM2`、`HardSecBench`、`HLS-Eval`、`Bench4HLS`、`RTL-OPT` —— 前沿模型骤降至 **15%–37%**，暴露出**层次化悬崖、形式化验证短板与并发语义盲区**。
3. **第三代（2025–2026，后端物理实现与 RTL-to-GDS 长程闭环）**：`ChiPBench`、`ORFS-Agent`、`FluxBench`、`SILICA-Bench`、`Build-A-Chip-Bench`、`EDATracer` —— 正式跨入真实物理规则（DRC/LVS/Hold/Setup/拥塞/功耗），暴露严峻的 **Sim-to-Silicon Gap（逻辑与物理鸿沟）**：前沿模型端到端综合得分仅 **8.7%–16.6%**，即使在合法运行率 ≥93% 的情况下也很难稳定产出 >5% 的真实 PPA 净增益。

---

## 二、重点质量审计：英伟达（NVIDIA）下场打造的三大标杆

| 基准 | 论文 / 出处 | 核心任务与规模 | 质量评级 | 前沿模型实测表现 | 核心价值与短板（我们的学术突破口） |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **VerilogEval v1/v2** | NVIDIA Research (ICCAD'23 / 2024) | 156 道 HDLBits 单模块 RTL 代码补全与 Spec-to-RTL | ⭐⭐⭐⭐ | 前沿模型 + Agent 达 **94%–97%**（已完全饱和） | 规范了硬件仿真 pass@k 范式；但扁平单文件、无物理指标 |
| **CVDP** | NVIDIA & Turing (`arXiv:2506.14074`, 2025) | **783 题 × 13 大类**（代码生成/修改/多模块 IP 复用 `cid05`/Lint & QoR `cid07`/Testbench 激励与检查器 `cid12-13`/SVA 断言 `cid14`/Debug `cid16`），首分 Non-Agentic 与 Agentic | ⭐⭐⭐⭐⭐ | pass@1 ($n=5$)：**Claude 3.7 ~34%**、**GPT-4.1 ~29%**、Llama 3.1 405B ~23%；切至 **Agentic 子集 GPT-4.1 暴跌 8% 至 21%**；验证断言类跌至**个位数~十几%** | **前端综合质量最高的开源基准**；但**零物理后端 P&R 与 PPA 评估** |
| **Build-A-Chip-Bench** | ChipAgents & NVIDIA (Oct 2026) | **12 步全流程端到端**（Spec $\rightarrow$ 架构 $\rightarrow$ 微架构 $\rightarrow$ RTL $\rightarrow$ 验证 $\rightarrow$ 综合 $\rightarrow$ Floorplan $\rightarrow$ 布局 $\rightarrow$ CTS $\rightarrow$ 布线 $\rightarrow$ 签核 $\rightarrow$ GDS）；使用 **OpenROAD + Nangate45**；典型大题如定制 `Qwen3-0.6B INT4` 推理加速器（400MHz, <6mm², <10W） | ⭐⭐⭐⭐⭐ | **Claude Fable 5.1 仅 16.6%**、**GPT-6 Astra 仅 8.7%**；虽有 ~40–65% 过功能仿真，但能通过物理硬门禁（0 DRC / 0 Hold）的骤降至 **10%–16%** | **极强权威背书**：证明 OpenROAD+Nangate45 是行业公认底座！<br/>**三大短板**：① 偏半封闭滚动榜，未全量开源社区即插即用沙箱；② 12 步捆绑导致严重**零分断层（Zero-Score Cliff）**，难解耦诊断瓶颈在前端还是后端；③ 缺少纯后端深度压榨及与传统 BO/RL 算法的对照 |

---

## 三、按芯片设计全链路的八大类别详尽分类调研（30+ 代表性工作）

### 类别 1：前端 RTL 代码生成、多文件架构与统一评测框（Frontend RTL & Architecture）
> **核心问题**：将自然语言 Spec / 上下文转化为功能正确、可综合的 Verilog/SystemVerilog 代码。  
> **质量最高代表**：`CVDP` (NVIDIA)、`TuRTLe` (BSC)、`ChipBench`、`NotSoTiny`、`RealBench`。

| Benchmark | 机构 / 会议 / arXiv | 规模与核心特点 | 工具链 | 质量 | 现有模型实测水平 | 主要局限 |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **CVDP** | NVIDIA & Turing (`arXiv:2506.14074`, 2025) | 783 题 × 13 类，Non-Agentic + Agentic，多文件 IP 复用与验证 | 开源仿真器 | ⭐⭐⭐⭐⭐ | Claude 3.7 ~34%, GPT-4.1 ~29% (Agentic 21%) | 无物理后端 P&R |
| **TuRTLe** | BSC / HPAI (`arXiv:2504.01986`, 2025) | **统一 Docker 评测框架**，整合 VerilogEval v2 + RTLLM v1.1/2.0 + VGen + RTL-Repo + NotSoTiny，支持语法/功能/综合/PPA | Verilator + Yosys + OpenLane/LibreLane | ⭐⭐⭐⭐⭐ | DeepSeek-R1 等推理模型领跑功能与综合，Base 模型强于补全、Instruct 强于 Spec2RTL | 侧重单次生成后综合评估，不含多轮后端物理调优 |
| **NotSoTiny** | BSC (`arXiv:2512.20823`, Dec 2025) | 数百个 **Tiny Tapeout 真实流片开源设计**，带自动时间去重防数据污染的“活体基准” | 开源仿真/综合 | ⭐⭐⭐⭐☆ | 显著难于传统 VerilogEval，暴露真实流片结构理解不足 | 以模块补全为主，非后端物理优化 |
| **ChipBench** | 学术界 (2025–2026) | 层次化 CPU IP（ALU/控制器/分支预测）、Debug、Python/SystemC 参考模型 | 开源仿真 | ⭐⭐⭐⭐☆ | 综合 ~37%；CPU IP <22%；深层嵌套模块从 0 生成趋近 **0%** | 无布局布线与物理签核 |
| **RealBench** | 学术界 (2025–2026) | 真实开源工业级 IP + 超长规格书 + 行覆盖率与形式化验证 | 仿真 + 形式化 | ⭐⭐⭐⭐☆ | 前沿模型仅个位数至低两位数 | 仅评前端功能正确性 |
| **ChipVerilog** | MLCAD / ICLR (2026) | OpenCores 来源 1,000+ 行跨模块层次化 IP（RISC-V/FPU/I2C） | 仿真 + 综合 | ⭐⭐⭐⭐ | 跨模块握手协议极易发生“handshake drift” | 偏前端多模块协同 |
| **RTL-Repo** | 学术界 (2024) | 数千个 GitHub 真实多文件 Verilog 仓库级代码补全 | 静态/仿真 | ⭐⭐⭐☆ | 中等，长跨文件依赖易丢接口 | 偏代码补全，缺完整测试闭环 |
| **VerilogEval v1/v2 & RTLLM v2.0** | NVIDIA (ICCAD'23/24) & DAC'24 | 156 题单模块 / 50 题算术控制模块 | iverilog / Verilator / Yosys | ⭐⭐⭐⭐ | VerilogEval v2 达 **94%–97%**；RTLLM v2.0 达 **55%–84%** | **已基本饱和** |

---

### 类别 2：高层次综合（HLS）与新一代硬件构建语言（HLS & Python/Chisel DSL）
> **核心问题**：跳过手写底层 Verilog，测大模型写 C/C++ HLS 或 Python 嵌入式硬件 DSL 的能力。  
> **质量最高代表**：`Bench4HLS` (`arXiv:2601.19941`)、`HLS-Eval` (`arXiv:2504.12268`)、`PyHDL-Eval` (Cornell)。

| Benchmark | 机构 / 会议 / arXiv | 规模与核心特点 | 工具链 | 质量 | 现有模型实测与特点 | 主要局限 |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **Bench4HLS** | 学术界 (`arXiv:2601.19941`, Jan 2026) | **170 个人工编写验证案例**（从算子核到复杂加速器），测编译/仿真/综合可行性与 PPA（pass@1/5/10） | Vitis HLS | ⭐⭐⭐⭐☆ | 揭示大模型在 HLS pragma（流水/展开/数组分区）与真实 PPA 权衡上差距显著 | 面向 FPGA/HLS 层，非 ASIC 物理布局布线 |
| **HLS-Eval** | 学术界 (`arXiv:2504.12268`, Apr 2025) | 首个模块化 Python HLS 评测框架，4 阶段门禁（可解析 $\rightarrow$ 可编译 $\rightarrow$ 可运行 $\rightarrow$ 可综合） | Vitis HLS | ⭐⭐⭐⭐ | pass@1 随门禁逐级大幅衰减 | 侧重生成与单点编辑 |
| **C2HLSC** | ACM TODAES (`arXiv:2406.09233`, 2024–25) | 标准软件 C/C++ 自动重构为可综合 HLS C（流式接口、循环边界、层次分治） | Catapult / Vitis HLS | ⭐⭐⭐⭐ | 工具反馈闭环显著提升可综合率 | 偏重构框架与案例集 |
| **PyHDL-Eval** | Cornell (`cornell-brg/pyhdl-eval`, 2024–25) | **168 题**，横向对比 Verilog 与 5 大 Python 硬件 DSL（PyMTL3 / PyRTL / MyHDL / Migen / Amaranth） | Verilator / Python | ⭐⭐⭐⭐ | LLM 在小众 Python 硬件 DSL 上 pass@1 远低于 Verilog（语料稀缺） | 前端行为仿真为主 |

---

### 类别 3：硬件验证、测试平台生成、调试与形式化证明（Verification, Debug & Formal）
> **核心问题**：芯片研发 60%–70% 人力消耗在验证！测 AI 写 Testbench、写 SVA 断言、定位修复 Bug 与审计单测质量。  
> **质量最高代表**：`CVDP (Verif 子集)`、`CorrectBench`、`AssertLLM2`、`AssertEval`、`VeriDebug`、`GateTruth`。

| Benchmark | 机构 / 会议 / arXiv | 规模与核心特点 | 工具链 | 质量 | 现有模型实测水平 | 主要局限 |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **CorrectBench (AutoBench 2.0)** | TUM / 学术界 (2024–25) | 自动生成自检 Testbench，引入**仿真反馈自验证与自纠错闭环** + 变异体 Eval2 验收 | 仿真器 | ⭐⭐⭐⭐☆ | 在复杂时序电路的 Testbench 有效率上大幅超越早期 AutoBench | 偏功能验证环节 |
| **AssertLLM / AssertLLM2** | 港科大等 (2024–26) | **83 个真实设计**，从 Spec 与波形生成 SVA 断言，v2 引入变异注错 RTL 考“防虫+捕虫” | 形式化工具 (JasperGold) | ⭐⭐⭐⭐☆ | 多 LLM 结构化管线大幅优于零样本 GPT-4o | 依赖商业形式化工具 |
| **AssertEval (OpenLLM-RTL)** | 学术界 (`arXiv:2503.15112`, Mar 2025) | 开源断言生成基准，覆盖密码/CPU/协议，配 Golden RTL 与形式化属性验证脚本 | 形式化 FPV | ⭐⭐⭐⭐ | 暴露语法对但形式化语义错的高发问题 | 不涉后端物理时序 |
| **VeriDebug** | 港城大等 (2025) | 统一评测 Bug 定位、错误分类与代码修复（对比嵌入+引导修复） | 仿真器 | ⭐⭐⭐⭐ | 定位 Acc@1 达 **67.2%**，修复 **64.7%**（远超基础开源 ~11.3% 及 GPT-3.5 ~36.6%） | 仅逻辑 Bug，不含时序/DRC 修复 |
| **FVEval** | 学术界 (2025) | 自然语言 $\rightarrow$ SVA 与直接 RTL 形式化属性推理 | JasperGold / 形式化 | ⭐⭐⭐☆ | 基础零样本近乎 0%；迭代 ProofLoop 可翻倍（约 ~21% pass@10） | 题量偏小、商业工具门槛 |
| **GateTruth** | 学术界 (2026) | 用变异测试专门**审计硬件 LLM Benchmark 自带 Testbench 的严谨度** | 仿真 + 变异引擎 | ⭐⭐⭐⭐ | 揭露不少早期前端基准存在单测漏检问题（极值得我们 Track B/C 借鉴！） | 属于单测质检元工具 |

---

### 类别 4：硬件安全、CWE 漏洞与木马检测（Hardware Security & Trust）
> **核心问题**：防止 AI 生成带硬件漏洞（CWE）、侧信道泄漏或硬件木马（Trojan）的芯片代码。  
> **质量最高代表**：`HardSecBench` (IJCAI 2026)、`HarmChip` (2026)、`VerilogLAVD` (ACL 2025)。

| Benchmark | 机构 / 会议 / arXiv | 规模与核心特点 | 质量 | 核心发现 |
| :--- | :--- | :--- | :---: | :--- |
| **HardSecBench** | IJCAI 2026 (`arXiv:2601.13864`) | **924 个任务**横跨 Verilog RTL 与底层固件 C，覆盖 **76 类硬件 CWE**（访问控制、资源隔离、调试接口等），基于执行证据的多 Agent 评估 | ⭐⭐⭐⭐⭐ | 当前硬件安全规模最大、最规范的 LLM 安全编码基准 |
| **HarmChip** | 学术界 (`arXiv:2604.17093`, Apr 2026) | 首个硬件安全越狱基准，测语义伪装诱导 LLM 植入**硬件木马、侧信道泄漏与 IP 窃取** | ⭐⭐⭐⭐ | 前沿通用模型在硬件语义伪装下极易失守安全护栏 |
| **VerilogLAVD / CHARGE / BugWhisperer** | ACL (`arXiv:2508.13092`) / VTS'25 / `Hack@DAC` | 解决 HDL 并发语义导致的漏洞漏检（属性图 VeriPG）、CWE 层次化断言生成与 SoC 漏洞检测 | ⭐⭐⭐⭐ | 揭示纯文本线性推理难以捕捉硬件并发漏洞 |

---

### 类别 5：逻辑综合与前端 RTL 级 PPA 优化（Synthesis & RTL-PPA Refactoring）
> **核心问题**：输入“功能正确但 PPA 很烂”的代码，考大模型重构微架构（流水线、资源复用、状态机、位宽精简）来提综合后 PPA。  
> **质量最高代表**：港科大 `RTL-OPT` (`arXiv:2601.01765`, 2026)。

| Benchmark | 机构 / 会议 / arXiv | 规模与核心特点 | 工具链 | 质量 | 现有模型实测与局限 |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **RTL-OPT** | **香港科技大学 HKUST** (`arXiv:2601.01765`, Jan 2026) | **36 对手工构造**“劣化 RTL vs 专家 Golden RTL”（组合/流水线/FSM/存储），用工业综合 + 形式化等价检查（CEC）定量测面积/功耗/WNS/TNS | **Synopsys DC** + CEC | ⭐⭐⭐⭐⭐ | 通用 LLM 裸跑极难达到专家上限，易破坏时序；指出弱 Yosys 流程易产生误判。<br/>**局限**：① 止步综合，**未跑 P&R 物理布局布线与 DRC**；② 强绑闭源 Synopsys DC |
| **Dr. RTL** | 港科大等 (2026) | 闭环 RTL 时序优化 Agent 与群组相对技能自进化框架 | 商业综合流 | ⭐⭐⭐⭐ | 显著超越零样本模型，但聚焦单点综合时序优化 |

---

### 类别 6：后端物理实现、布局布线、DSE 调参与产物诊断（Backend P&R, DSE & Artifact Analysis）
> **核心问题**：**这是我们 Track A 的最直接核心战场！** 覆盖宏单元布局、后端流程参数调优（DSE）、脚本生成、源码优化与海量日志/报告诊断。  
> **特别重点剖析最直接前身 `ORFS-Agent` (`arXiv:2506.08332`) 与 `ChiPBench` (NeurIPS'24)！**

| Benchmark / 工作 | 机构 / 会议 / arXiv | 规模与核心特点 | 工具链 | 质量 | 现有模型/算法实测水平 | 精准局限（留给我们的空白！） |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **ORFS-Agent** *(最直接前身！)* | Ghose et al. (`arXiv:2506.08332`, 2025–26) | 用 LLM Agent 迭代调 OpenROAD-flow-scripts 参数，测 **ASAP7 & SKY130HD 上 6 个设计**（AES/IBEX/JPEG 等），对比官方贝叶斯调参 **OR-AutoTuner** | **OpenROAD (ORFS)** | ⭐⭐⭐⭐⭐ | 思考模型（Claude Sonnet 4.6 / Kimi K2.5）**少用 40% 迭代次数**超越 BO（线长 +1.0%, 有效时钟 +1.3%, COMBO +2.7%）；开源 Kimi K2.5 距闭源旗舰仅差 0.24% | ① 是 **Agent 方法论文而非标准化防作弊 Bench**（仅 6 题、缺隔离重跑 Judge 与哈希锁）；② **缺完整 Power + Area + Perf 三维商业画像**（用线长做面积代理）；③ 无宏摆放、无多模态版图诊断、无 Track B/C 演进 |
| **ChiPBench** | **中科大 MIRALab-USTC** / 华为等 (**NeurIPS 2024**, [GitHub](https://github.com/MIRALab-USTC/ChiPBench)) | **20 个真实电路**（CPU/GPU/NPU），用 OpenROAD 全流程出真实 PPA 评测 **AI 宏单元布局算法**（AlphaChip / MaskPlace / ChiPFormer / AutoDMP） | **OpenROAD** | ⭐⭐⭐⭐⭐ | 震撼发现：多数在 HPWL 代理指标上刷 SOTA 的 RL 布局算法，跑完真实 P&R 后 PPA 反而不如传统解析法！ | **评的是专用 RL/视觉宏摆放算法，不是 LLM / Coding Agent** |
| **OR-AutoTuner & AutoDMP** | UCSD / NVIDIA (ISPD'23) | OR-AutoTuner 是 OpenROAD 官方基于 Ray/BO/PBT 的自动调参框架；AutoDMP 基于 GPU DREAMPlace 做宏+标准单元协同 DSE | OpenROAD / DREAMPlace | ⭐⭐⭐⭐⭐ | 极佳的**非 LLM 传统黑盒优化对照基线（Baseline）** | 传统数学黑盒优化器，无法理解语义与跨层改架构 |
| **EDATracer** | Tieu et al. (`arXiv:2608.xxxxx`, Aug 2026) | 面向海量 EDA 日志/报告/网表分析的 **90 题知识图谱诊断 Benchmark** | EDA 产物解析 | ⭐⭐⭐⭐ | 知识图谱+语义索引大幅提升长日志定位与 Debug 效率 | 仅测“看懂报告答题”，不执行闭环修改与重跑优化 |
| **EDA-Corpus / ORD-QA & ChatEDA-Bench** | 学术界 / 港中文 (2023–25) | 1,000–1,500 条 OpenROAD 文档 QA + Tcl/Python 脚本对；ChatEDA 测多 Agent (AutoMage) 调通流程 | OpenROAD | ⭐⭐⭐☆ | 微调控制器 AutoMage 显著优于早期通用模型 | 只测“语法正确与跑通脚本”，**不测多轮 RSI 卷 PPA 上限** |
| **MCP4EDA & AuDoPEDA** | 学术界 (2025–26) | MCP4EDA 用 MCP 接 Claude/Cursor 与 OpenROAD 做闭环感知；AuDoPEDA 让 Coding Agent 直接改 OpenROAD C++ 源码提 QoR | OpenROAD / OpenLane | ⭐⭐⭐⭐ | 证明了工具闭环与代码级优化对物理 PPA 的真实增益 | 偏 Agent 框架演示，缺乏标准化防作弊题库与公开多模型榜单 |

---

### 类别 7：端到端全流程自主芯片设计（End-to-End Agentic RTL-to-GDS）
> **核心问题**：长程 Agent 接管跨阶段工具链，直出可流片 GDSII 版图与真实 PPA。  
> **质量最高代表**：`Build-A-Chip-Bench` (NVIDIA)、`SILICA-Bench` (ICLR'27 sub)、`FluxBench` (`arXiv:2607.17528`)。

| Benchmark | 机构 / 会议 / arXiv | 规模与核心特点 | 工具链 | 质量 | 现有模型实测水平 | 核心发现与局限 |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **Build-A-Chip-Bench** | **ChipAgents & NVIDIA** (Oct 2026) | 12 步全流程 Spec $\rightarrow$ OpenROAD (Nangate45) $\rightarrow$ GDS；严苛硬门禁 + 相对 PPA | **OpenROAD + Nangate45** | ⭐⭐⭐⭐⭐ | **Claude Fable 5.1 仅 16.6%**、**GPT-6 Astra 仅 8.7%** | 最高立意标杆；但半封闭滚动榜 + 12 步捆绑导致严重零分断层，无法细分归因 |
| **SILICA-Bench** | 学术界 (ICLR 2027 sub `#56808`, 2026) | **36 个跨 8 领域设计**，测长程 Agent 的经验证 RTL-to-GDS 物理改进；提出 **Protected Post-Route Replay** | 商业 RTL-to-GDS 流 | ⭐⭐⭐⭐⭐ | 合法率 ≥ **93%**，但**无任何 Joint 系统能在超 1/3 任务上稳定取得 >5% 真实 PPA 提升**，大量优化实为倒退 | 与我们理念最接近；但**绑定闭源商业流程**导致社区难以复现与并发 RL，且无多工艺/多模态版图诊断 |
| **FluxBench / FluxEDA** | Chen et al. (`arXiv:2607.17528`, Jul 2026) | PicoRV32 工业 55nm（350/700 MHz），提出 **Token ROI** 与阶段完成度 | 商业 EDA + 55nm | ⭐⭐⭐⭐☆ | 状态化 Agent FluxEDA 得分 96–98（100%完成），比通用 **Claude Code + EDA Skills 高 8.39×**（CC 仅 2/8–3/8 完成 ECO，31.7% 死于 Tcl 报错；Token ROI 差距达 **141×**） | **仅单个电路（PicoRV32）**，且强绑定商业 55nm 流程无法开源 |
| **NL2GDS / CHIA / ChipOmni** | 学术界 (`arXiv:2606.27350` 等, 2025–26) | NL2GDS 测自然语言到 OpenLane 版图（ISCAS'85/89）；CHIA 测循环图软硬件协同；ChipOmni 测 OpenROAD 闭环清 DRC | OpenROAD / OpenLane | ⭐⭐⭐☆ | 探索了多工具循环与 DRC 修复闭环 | 题库规模偏小或偏方法框架而非通用评测集 |

---

### 类别 8：模拟电路与多模态物理预测数据集（Analog & Physical Prediction）
- **`CircuitNet 1.0 / 2.0 / 3.0`**（北大等，2022–2026，⭐⭐⭐⭐⭐）：大规模多模态物理设计数据集（拥塞、IR Drop、DRC 预测），最新扩散模型（GIF）在 IR Drop 上达 **0.78 SSIM / 0.95 Pearson**。*定位：静态预测数据底座，非 Agent 交互优化评测。*
- **`AnalogCoder / AnalogCoder-Pro`**（2024–2026，⭐⭐⭐⭐⭐）：13–30 类模拟电路拓扑生成与器件尺寸优化（SPICE 闭环 + 贝叶斯调参，通关 28–30 类电路）。*定位：模拟电路标杆，与数字 P&R 互补。*
- **`ChipNeMo`**（NVIDIA，2023–2024，⭐⭐⭐⭐）：芯片领域大模型训练范式先驱（工程 QA、EDA Tcl、Bug 总结），评测集未对外开源。

---

## 四、核心学术定位（Paper Positioning）：为什么审稿人会认可 `ChipRSI-Bench`？

通过上述 **8 大类、30+ 篇文献**的交叉比对，我们精准锁定了 2026 年底最稀缺、最具顶会录用价值的 **Research Gap**：

| 维度 | `CVDP` (NVIDIA) | `ChiPBench` (NeurIPS'24) | `RTL-OPT` (HKUST) | `ORFS-Agent` (`2506.08332`) | `FluxBench` (`2607.17528`) | `SILICA-Bench` (ICLR'27 sub) | `Build-A-Chip` (NVIDIA) | **`ChipRSI-Bench` (Ours)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **100% 开源 Docker 可复现** | ✅ | ✅ | ❌(DC) | ✅ | ❌(55nm) | ❌(商业流) | ⚠️(半封闭) | **✅ (ORFS)** |
| **面向 LLM/Coding Agent** | ✅ | ❌(RL算法) | ✅ | ✅ | ✅ | ✅ | ✅ | **✅ (Codex/CC/RL)** |
| **真实 P&R 物理签核 PPA** | ❌ | ✅ | 仅综合 | 缺总功耗/面积画像 | ✅ | ✅ | ✅ | **✅ (Fmax+Power+Area)** |
| **强防作弊隔离重跑 Judge** | ✅ | ✅ | ✅(CEC) | ❌ | ✅ | ✅ | ✅ | **✅ (6重门禁+Replay)** |
| **避免“零分断层”分层梯度** | ✅ | — | ✅ | 单层(6题) | 单电路 | 部分 | ❌(16.6%) | **✅ (Track A→A+→B→C)** |
| **多工艺×多商业权重合成** | ❌ | ❌ | ❌ | ❌(2工艺无权重) | ❌ | ❌ | ❌ | **✅ (3工艺×4画像)** |
| **系统对标传统黑盒 BO/RL** | — | ✅ | ❌ | ✅(OR-AutoTuner) | ❌ | ❌ | ❌ | **✅ (同预算 BO/Optuna)** |
| **多模态版图诊断（视觉拥塞图）** | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **✅ (原生 WebP 拥塞/路径图)** |

### 写给审稿人的 4 个不可替代贡献（可以直接作为论文 Introduction 的 4 条 Contributions）
1. **解决“闭源不可复现”与“端到端零分断层”双重死结**：现有物理级 Agent 评测要么绑定闭源商业工具（`RTL-OPT / FluxBench / SILICA-Bench`），要么 12 步全捆导致 8%–16% 零分断层（`Build-A-Chip-Bench`）。我们基于国际公认的 **OpenROAD 开源底座**，构建**分层解耦（Track A $\rightarrow$ A+ $\rightarrow$ B $\rightarrow$ C）、零 NDA、可百容器并发**的标准基准。
2. **从 `ORFS-Agent` 的 6 题方法探索升级为严谨的防作弊标准化评测体系**：补齐完整三维签核指标（有效主频 $F_{\text{eff}}$ + 总功耗 + 核心面积）与 6 道一票否决硬门禁（SHA-256 源码锁 + Protected Post-Route Replay + 0 DRC / 0 Hold），引入 **IP × 3 大工艺（130nm/45nm/7nm）× 4 种商业权重画像** 的题目合成法与 Headroom 质检，淘汰优化空间 <10% 的死题。
3. **直面最硬核的科学问题——大模型推理 vs. 传统黑盒优化**：在同一套隔离预算下横向对比 **Codex CLI / Claude Code / Gemini / 开源代码模型** 与 **OpenROAD AutoTuner（贝叶斯优化）/ Random Search**，定量绘制 **RSI 迭代收敛曲线** 与 **Token ROI**，回答“大模型在真实芯片物理优化上到底强在哪、贵不贵”。
4. **开创多模态物理版图诊断与双引擎交叉验证**：利用 OpenROAD 原生渲染的**拥塞热力图与最差关键路径图**，首次系统消融“纯文本报告 Agent vs. 视觉多模态芯片 Agent”；并在高校合法 Synopsys 集群小样本子集上做 **OpenROAD $\leftrightarrow$ Synopsys 排名相关性交叉验证**，打消工业界对开源工具链外推性的全部顾虑。
