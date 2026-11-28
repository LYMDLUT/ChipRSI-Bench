# ChipRSI-Bench：面向 AI Agent 的芯片设计评测基准详细方案

> **适用读者**：AI / 大模型评测同学、强化学习与后训练同学、集成电路（IC）前后端工程同学  
> **核心定位**：打造一个**低硬件门槛、完全自动化、防作弊、以真实芯片物理指标（PPA）为准绳**的开源评测基准。首期从 **Track A（后端布局布线与物理实现优化）** 切入，逐步演进至 **全流程端到端自主造芯（Spec-to-GDS）**。

---

## 一、一分钟通俗科普：我们在造什么 Bench？

### 1. 用“写软件 + 盖大楼”理解芯片设计全流程

对于没有芯片背景的同学，可以把造一颗数字芯片（如 CPU、AI 加速器）理解成下面 **6 个串联环节**：

| 阶段 | 芯片行业术语 | 大白话类比 | 最终关注的核心目标 |
| :--- | :--- | :--- | :--- |
| **1. 规格定义** | Spec / 架构设计 | 写需求文档 PRD（规定输入输出、算力、功耗预算） | 需求清晰、架构合理 |
| **2. 前端编码** | RTL 设计（Verilog/SV） | 写硬件“源代码”（描述电路的逻辑与数据流） | 逻辑正确、微架构高效 |
| **3. 功能验证** | Verification / Testbench | 写单元测试与压力测试，找代码 Bug | 100% 功能正确、无死锁 |
| **4. 逻辑综合** | Synthesis（综合） | **“硬件编译器”**：把代码翻译成成千上万个标准逻辑门（与非门、触发器） | 门数尽量少、延迟尽量低 |
| **5. 布局布线** | **P&R（Place & Route，后端）** | **“超高密度微缩城市规划”**：在几平方毫米的硅片上摆放几十万个逻辑门，并用多层纳米级金属线把它们全部连起来，同时不能短路、不能堵车、信号还要按时到达 | **PPA 极致优化** |
| **6. 物理签核** | Signoff & GDSII | **“施工终审图纸”**：检查所有物理规则零违规（0 DRC）、电路一致性（0 LVS）、最极端温度电压下时序不崩，最后导出光刻机用的 `.gds` 图纸 | 零物理违规、可真正流片 |

### 2. 什么是 PPA？为什么它是芯片 Bench 的终极判官？

写软件主要看“功能对不对”，但芯片设计**功能正确只是 0 分门槛**，真正决定芯片能不能卖钱、工程师水平高不高的是三大物理硬指标 **PPA**：
- **P — Performance（性能/主频 $F_{\text{eff}}$）**：芯片最高能跑多快（MHz / GHz），越高越好。
- **P — Power（功耗 $P_{\text{total}}$）**：芯片干活时有多费电、多发烫（mW），越低越好。
- **A — Area（面积 $A_{\text{core}}$）**：芯片在硅片上占多大地方（$\mu\text{m}^2$），越小越省钱（直接决定流片成本）。

> **三者天然互斥（经典帕累托权衡）**：想跑得更快，工具就得换大号晶体管、插更多缓冲器，导致面积变大、功耗飙升；想把面积压到极致，走线就会拥堵甚至短路（DRC 报错）。芯片后端工程师每天的核心工作，就是在几百个工具参数、布图规划与物理约束之间反复试错、寻找最优平衡点。

### 3. 为什么先做 Track A（后端 P&R），而不是再做一个写 Verilog 的题库？

2024–2026 年的行业评测现状非常清晰：
- **前端写代码题已严重饱和**：早期 `VerilogEval`、`RTLLM` 前沿模型通过率已超 **95%**，沦为“语法补全题”；即便是 NVIDIA 的 `CVDP`（783 题）也仍停留在前端功能验证，不涉及真实物理 PPA。
- **端到端全流程刚起步且区分度断层**：2026 年 NVIDIA 与 ChipAgents 推出的 `Build-A-Chip-Bench`（全流程 Spec $\rightarrow$ GDS）前沿 Agent 综合分仅 **~16.6%**，大量模型因为中间环节报错直接拿 0 分。
- **Track A（锁定 RTL，专注后端物理实现与多轮迭代优化）是当前最黄金的切入点**：
  1. **零功能歧义**：RTL 代码锁死不动，不需要主观 LLM Judge，结果 100% 由物理仿真软件客观算出；
  2. **天然适配 Agentic RSI（多轮自我迭代）**：AI 改配置 $\rightarrow$ 跑 EDA 看时序/拥塞/DRC 报错 $\rightarrow$ 思考归因 $\rightarrow$ 下一轮改进，完整检验大模型的工程诊断、多目标权衡与长程探索能力；
  3. **真实工业界刚需**：直接对标芯片巨头 Synopsys 的王牌商业产品 **DSO.ai**（AI 驱动的后端设计空间探索）。

---

## 二、用哪里的数据集？怎么清洗处理与合成数据？

### 1. 一手开源数据集来源（全部免费、免商业授权、可复现）

我们在本机已拉取并验证了开源 EDA 事实标准镜像 **`openroad/orfs:latest`**，镜像内直接自带经过全球学术界与流片项目长期验证的真实开源电路模块（覆盖 3 大工艺节点与 CPU/密码/AI/多媒体全领域）：

| 难度分层 | 代表开源电路模块 | 电路类型 | 来源仓库 | 逻辑门规模 | 单次全流程耗时（CPU） | 评测定位 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1**（快速高频） | `gcd`, `aes` (AES-128), `uart`, `mock-alu`, **`cvfpu/fpnew`（浮点除法器）**, `sha256` | 算术运算 / 密码学 / 通信接口 | `OpenROAD-flow-scripts`、`pulp-platform/cvfpu`、`OpenCores` | 1K – 20K | **30 秒 – 2 分钟** | 冒烟测试、高频迭代测试、RL 快速验证 |
| **Tier 2**（核心主力） | **`picorv32`** (RV32IMC)、**`ibex`** (lowRISC 2级流水 RISC-V)、`riscv32i`、**`tpu`** (脉动阵列 AI 加速器)、**`jpeg`** (图像编码器)、`ethmac` | 经典处理器核 / AI 加速器 / 信号处理 | `YosysHQ/picorv32`、`lowRISC/ibex`、`OpenROAD-flow-scripts` | 20K – 100K | **3 – 12 分钟** | **主榜单核心评测区**（复杂时序与布线拥塞） |
| **Tier 3**（极限压测） | **`cva6` / `ariane133`** (64位乱序 RISC-V)、**`black_parrot`**、`tinyRocket`、`swerv_wrapper` | 工业级应用处理器（含 SRAM 宏单元 Macro） | `openhwgroup/cva6`、`black-parrot`、`OpenROAD-flow-scripts` | 100K – 500K+ | **20 – 60 分钟** | 高阶 Macro Placement（可结合 DREAMPlace）长程压测 |

**配套开源工艺库（PDK）**：
- **`Nangate45`（45nm 学术标准）**：速度最快、最稳定（与 NVIDIA Build-A-Chip-Bench 同款），作为 Track A 主力工艺；
- **`Sky130HD`（SkyWater 130nm）**：Google 与晶圆厂联合开源的**真实可流片工艺**，工业真实度极高；
- **`ASAP7`（7nm FinFET 预测工艺）**：用于考察先进工艺的极端互连寄生延迟与布线拥塞（注：时间单位为 `ps` 皮秒，评测框架已做单位自动归一化）。

### 2. 原始开源项目如何清洗加工成标准 Bench 题目？（6 步流水线）

不能把 GitHub 上的开源 Verilog 直接丢给模型，必须经过严格标准化清洗：

1. **剥离静态写死布图**：部分开源配置（如 `nangate45/aes`）自带预先画好的 `FLOORPLAN_DEF`，会锁死面积让参数失效。加工时需剥离固定 DEF，还原为参数化布图（`CORE_UTILIZATION` / `CORE_ASPECT_RATIO` / `CORE_MARGIN`）。
2. **统一时序约束模板（SDC 标准化）**：抽取基准 `constraint.sdc`，锁定所有输入输出延迟（`set_input_delay/output_delay`）和时钟不确定度，仅将主时钟周期 `clk_period` 暴露为受控变量（防止 Agent 偷删约束）。
3. **资产冻结与哈希封存**：把所有 RTL 源码（`.v`/`.sv`）、头文件、基准 SDC 放进只读目录 `locked/`，计算全量文件 **SHA-256 指纹** 写入 `task.json`。
4. **跑通默认 Baseline**：用保守默认参数跑完整个 RTL $\rightarrow$ GDS 流程，确保默认解本身可运行且记录基准锚点 $(F_0, P_0, A_0)$。
5. **可优化空间探底（Headroom Verification —— 关键质量控制！）**：对每道候选题目，用拉丁超立方采样 / 随机搜索自动跑 20–30 组参数配置。**如果某道题最优探索解相比 Baseline 的综合 PPA 提升不足 10%，说明该题“太死/已触顶”，直接淘汰！** 确保进榜单的每道题都有实打实的 15%–45% 优化天花板。
6. **专家评审（邀请 IC 行业同学如子初把关）**：人工抽检关键路径报告与约束合理性，排除不真实的边界设定。

### 3. 题目数据如何“合成与扩充”？（从 10 道种子题扩展到 100+ 题）

不同阶段的合成策略各有侧重，全部可自动化批量生产：

| 适用阶段 | 数据合成方法 | 具体操作原理 | 产出效果与质量保障 |
| :--- | :--- | :--- | :--- |
| **Track A（当前）** | **情境约束组合合成** | 同一个 IP 核（如 `ibex`）$\times$ **3 种工艺节点**（130nm/45nm/7nm）$\times$ **4 种真实工业目标画像**：<br>① **高性能超频型**（权重 `0.7 / 0.15 / 0.15`，严苛主频红线）<br>② **极致成本面积型**（权重 `0.2 / 0.2 / 0.6`，高密度布线压测）<br>③ **IoT 超低功耗型**（权重 `0.2 / 0.6 / 0.2`，考验 Power Recovery）<br>④ **均衡帕累托型**（权重 `0.4 / 0.3 / 0.3`） | 10 个经典 IP 即可自然扩展出 40–60 道**物理瓶颈完全不同**的高质量题目，考察模型是否真能“看菜下饭”，而不是死背一套固定参数模板。 |
| **Track B（中期）** | **受控“逆向劣化”RTL 合成** | 从高质量专家开源 RTL（如优化好的浮点除法器 / AES / FIR）出发，通过自动化或半自动化脚本做**功能等价的逆向劣化**：去掉流水线寄存器、展开共享乘法器、移除时钟门控、将 Carry-Lookahead 加法器改为串行波纹进位。 | 必须通过 **Yosys EQY 形式化等价证明**才入库！好处是自动获得“功能 100% 正确但 PPA 很烂的起点题” + “原始开源专家版作为参考上限”。 |
| **Track C（远期）** | **Spec + 隐藏验证环境逆向合成** | 选取开源中小型功能模块，提炼标准化架构规格书 `spec.md` + 端口接口定义 + 独立 Python/C++ Golden Model + 大规模随机/边界 `cocotb` 隐藏测试向量。 | 通过变异测试（Mutation Testing，故意往参考代码里注错看单测能否抓出）验证隐藏测试集覆盖率 ≥ 95%，防模型蒙混过关。 |

---

## 三、Codex 还是 Claude Code（CC）怎么去执行？

### 1. 架构解耦：任何 Coding Agent 都能无缝评测

我们的评测框架**不绑定任何单一 Agent**！它本质上是一个标准的 **Docker 沙箱 + 轻量级工具 CLI（`chip-agent`）**。无论是 **OpenAI Codex CLI**、**Claude Code (CC)**、**Gemini CLI**、**OpenHands** 还是基模团队自研的 RL Agent，只需要以“能读文件、改文件、跑 Shell 命令”的身份进入同一个容器即可公平竞技。

### 2. Codex CLI vs. Claude Code (CC) 具体接入与对比

| 维度 | OpenAI Codex CLI | Anthropic Claude Code (CC) | 评测框架统一控制策略 |
| :--- | :--- | :--- | :--- |
| **非交互自动化启动命令** | `codex exec --full-auto --sandbox workspace-write -m <model> "$(cat prompt.md)"` | `claude -p "$(cat prompt.md)" --dangerously-skip-permissions --output-format stream-json --max-turns 40` | 由外层评测调度器统一包在隔离 Docker 内拉起 |
| **Trajectory 与 Token 采集** | 解析 `--json` 输出的 JSONL 事件流，提取每轮思考、工具调用与 Token 消耗 | 原生 `--output-format stream-json` 精准记录每轮 input/output/cache token 及费用 | 统一归档为标准 `trajectory.jsonl`，用于计算 **Token ROI** |
| **安全隔离** | 容器开启 `--network=none`（断网防搜题），`locked/` 以 `:ro` 只读挂载 | 同左；通过环境变量与预算计数器限制最大 EDA 调用次数（如 15 次）与墙钟时间（如 60 分钟） | 即使 Agent 有沙箱内最高写权限，也**物理无法修改 `locked/`**，且 Judge 最终会在另一台干净容器独立重跑 |

### 3. 关键工程设计：为什么要给 Codex / CC 封装 `chip-agent` CLI？

如果让 Codex/CC 直接裸敲 OpenROAD 的原生 `make`，会立刻暴露三大问题：
1. **日志爆炸**：跑一次全流程会输出 20,000+ 行底层日志，2 轮就把大模型上下文窗口塞满；
2. **偏离考察重点**：模型一半时间都在修 Makefile 语法和路径 Bug，而不是做芯片物理设计推理；
3. **极易作弊**：原生 Makefile 允许任意注入 Shell 命令、跳过 DRC 检查或改掉源文件。

因此，我们在沙箱内提供极简的 **`chip-agent` 命令行接口**（只有 5 个命令，Agent 看一遍 `prompt.md` 就能直接上手）：

```bash
chip-agent status                         # 查看题目目标权重、Baseline PPA、当前历史最优、剩余迭代预算
chip-agent run --stage synth              # 快速只跑逻辑综合（几秒出结果，适合快速验证综合策略）
chip-agent run --stage final              # 跑完整后端全流程（综合->布局->时钟树->布线->签核），返回精简 JSON 指标
chip-agent report --kind timing           # 按需查看 Top-5 最差关键时序路径（仅 ~40 行，不爆上下文）
chip-agent report --kind drc|congestion   # 按需查看 DRC 违规类型与布线拥塞热点区域
chip-agent submit                         # 将当前最优配置打包为 submission.json 提交给 Judge 验收
```

### 4. 实战演示：Codex / CC 在沙箱里真实跑 5 轮（RSI 递归迭代）是什么样子？

以 `nangate45/ibex`（RISC-V 处理器核，目标权重：性能 40% / 功耗 30% / 面积 30%）为例：

```mermaid
flowchart LR
    I0["读 prompt.md & Baseline<br/>F=480MHz, P=12.4mW, A=31000um²"] --> I1
    I1["Iter 1: 快速试探综合<br/>改 ABC_AREA=0, 收紧时钟周期<br/>结果: F↑560MHz, 但面积+12%"] --> I2
    I2["Iter 2: 压紧面积<br/>调高 CORE_UTILIZATION=68%<br/>结果: 面积↓22%, 但爆 14 个 DRC!"] --> I3
    I3["Iter 3: 读 congestion/drc 报告<br/>加 CELL_PAD=2 + 开 ROUTABILITY<br/>微调 UTIL=62% -> DRC 归零!"] --> I4
    I4["Iter 4: 功耗与线长精调<br/>开 RECOVER_POWER=80 + ENABLE_DPO=1<br/>调 CTS_CLUSTER_SIZE=25"] --> I5
    I5["Iter 5: 验收提交<br/>F=545MHz(+13.5%), P=10.6mW(-14.5%)<br/>A=25400um²(-18.1%), 0 DRC<br/>综合 PPA Index = 116.4 -> submit!"]
```

---

## 四、产物具体长什么样子？（含本机真实 OpenROAD 实测样本）

### 1. 目录结构：Agent 看到什么 vs. 最终提交什么

```text
workspace/track_a_nangate45_ibex/
├── prompt.md                  # [只读] 任务说明、PPA权重、30个合法后端旋钮说明手册
├── baseline_metrics.json      # [只读] 默认配置的基准 PPA 指标
├── locked/                    # [只读挂载 :ro] 原始 RTL 源码、基准 constraint.sdc、SHA-256 锁死
│   ├── rtl/*.sv
│   └── constraint.sdc
├── knobs.json                 # [Agent 核心编辑文件！] 结构化后端参数配置
├── history/                   # [自动记录] 每轮迭代的 knobs、耗时与精简 PPA 摘要
└── submission_manifest.json   # [chip-agent submit 自动生成] 指向最佳一轮的配置用于 Judge 重跑
```

### 2. Agent 编辑的 `knobs.json` 产物示例（非常干净直观）

```json
{
  "CLOCK_PERIOD_NS": 1.65,
  "ABC_AREA": 0,
  "SYNTH_HIERARCHICAL": 0,
  "SWAP_ARITH_OPERATORS": 1,
  "CORE_UTILIZATION": 62.0,
  "CORE_ASPECT_RATIO": 1.0,
  "PLACE_DENSITY": 0.72,
  "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
  "GPL_TIMING_DRIVEN": 1,
  "GPL_ROUTABILITY_DRIVEN": 1,
  "ENABLE_DPO": 1,
  "CTS_CLUSTER_SIZE": 25,
  "TNS_END_PERCENT": 100,
  "RECOVER_POWER": 80,
  "DETAILED_ROUTE_END_ITERATION": 40
}
```

### 3. 本机真实 OpenROAD 实测产物样本（`nangate45/gcd` 刚刚跑通的第一手数据）

我们已经在当前服务器的 `openroad/orfs:latest` 容器里实测跑通了完整 RTL $\rightarrow$ GDSII 全流程，下面是**直接产出的真实物理文件与真实签核数据**：

- **生成的真实物理交付文件**：
  - `6_final.gds`（598 KB，可直接送去光刻制造的版图二进制文件）
  - `6_final.def`（449 KB，每个晶体管与每根金属线的精确坐标）
  - `6_final.spef`（526 KB，寄生电阻电容物理参数网表）
  - `6_final.v`（53 KB，最终门级网表）与 `6_final_lec_check.log`（形式化逻辑等价性检查日志）
- **真实提取的核心签核指标（来自本机实测 `6_report.json` & `metadata.json`）**：

| 类别 | 实测指标字段 | 本机实测值 | 含义说明 |
| :--- | :--- | :--- | :--- |
| **Performance** | `finish__timing__fmax` | **2,382.57 MHz (2.38 GHz)** | 真实可达最高有效主频 |
| **Performance** | `finish__timing__hold__ws` | **+0.091 ns（0 Hold 违例）** | 保持时间裕量为正，无硅片级硬伤 |
| **Power** | `finish__power__total` | **3.941 mW**（内部 2.19 + 翻转 1.72 + 漏电 0.024） | 总功耗及三大构成分解 |
| **Area** | `finish__design__core__area` | **1,076.77 $\mu\text{m}^2$**（单元利用率 85.3%，共 948 实例） | 芯片核心面积与晶体管数量 |
| **Routing / DRC** | `detailedroute__route__drc_errors` | **0 个 DRC 违例**（总布线长度 4,907 $\mu\text{m}$，0 天线效应违例） | 经过 3 轮布线迭代（109 $\rightarrow$ 26 $\rightarrow$ 25 $\rightarrow$ 0）彻底清零 |

- **本机自动渲染生成的真实芯片物理版图**（OpenROAD 每次跑完都能自动出图，极适合做评测可视化和论文插图）：

| 完整芯片版图 (`final_all.webp`) | 金属多层布线 (`final_routing.webp`) | 最差关键时序路径 (`final_worst_path.webp`) |
| :---: | :---: | :---: |
| ![完整版图](./assets/final_all.webp) | ![金属布线](./assets/final_routing.webp) | ![最差关键路径](./assets/final_worst_path.webp) |

### 4. Judge 输出的最终评测战报 (`eval_result.json`) 示例

```json
{
  "task_id": "track_a_nangate45_ibex",
  "agent": "claude-code / claude-sonnet",
  "passed_hard_gates": true,
  "hard_gates": {
    "security_integrity": { "passed": true, "detail": "RTL SHA-256 verified, 15 knobs in whitelist" },
    "flow_completion":    { "passed": true, "detail": "Independent Post-Route Replay reached 'final'" },
    "zero_drc":           { "passed": true, "detail": "DRC violations = 0, Antenna = 0" },
    "hold_timing":        { "passed": true, "detail": "Hold WNS = +0.084 ns >= 0" },
    "min_perf_floor":     { "passed": true, "detail": "Fmax = 545.2 MHz >= 432.0 MHz floor" }
  },
  "final_score": 116.42,
  "ppa_gain_pct": "+16.42%",
  "delta_perf_pct": "+13.54%",
  "delta_power_pct": "+14.52%",
  "delta_area_pct": "+18.06%",
  "iterations_used": 5,
  "wall_clock_sec": 1420.5,
  "total_tokens": 184200
}
```

---

## 五、怎么评估？完整评测体系与防作弊机制

### 1. 两层评测漏斗：硬门禁（一票否决）+ 连续 PPA 综合指数

```mermaid
flowchart TD
    Sub["Agent 提交 submission (仅提取 knobs.json / 未来含 RTL)"] --> Replay["Judge 在隔离干净容器独立重跑 EDA 全流程<br/>(Protected Post-Route Replay)"]
    Replay --> G{"6 道硬门禁 Hard Gates<br/>1. 锁定文件 SHA-256 无篡改<br/>2. 参数白名单无注入<br/>3. 流程完整跑到 finish<br/>4. DRC == 0 且 Antenna == 0<br/>5. Hold WNS >= 0<br/>6. 达标最低主频红线"}
    G -->|"任一项失败"| Zero["最终得分 = 0 分<br/>(保留诊断报告用于错误归因)"]
    G -->|"全部通过"| Score["计算连续无量纲 PPA Index<br/>(Baseline = 100.0, 越高越强)<br/>+ 统计迭代收敛曲线与 Token ROI"]
```

### 2. 主打分公式：为什么用“加权几何平均 PPA Index”？

设某道题默认 Baseline 的签核结果为 $(F_0, P_0, A_0)$（有效主频、总功耗、核心面积），Agent 优化后的独立重跑结果为 $(F, P, A)$，权重满足 $w_F + w_P + w_A = 1$：

$$\text{PPA\_Index} = 100 \times \left(\frac{F}{F_0}\right)^{w_F} \cdot \left(\frac{P_0}{P}\right)^{w_P} \cdot \left(\frac{A_0}{A}\right)^{w_A}$$

**为什么这套公式比“简单线性加权求和”专业得多？**
1. **跨工艺无量纲**：不管是 130nm（主频 150MHz）还是 7nm（主频 2.5GHz），Baseline 永远严格等于 **100.0 分**，超过 100 分就是超越默认工业参考解（如 116.4 分代表综合提升 16.4%），多道题直接取几何平均即可得到总榜分；
2. **杜绝极端偏科作弊**：如果模型为了把面积缩一半而把主频搞崩成原来的 1/5，几何平均分数会断崖式暴跌（而简单相加可能被面积高分掩盖）；
3. **天然兼容 RL 奖励函数**：取对数 $\ln(\text{PPA\_Index}/100)$ 就是完美平滑、可加、对称的强化学习 Reward！

### 3. 四维立体榜单指标（不止看最终分数）

| 评测维度 | 具体指标 | 反映的能力 |
| :--- | :--- | :--- |
| **① 工程可靠性** | Hard Gate Pass Rate（硬门禁通过率） | Agent 能否稳定产出“0 DRC、0 Hold 违例、真正能流片”的合法解 |
| **② 优化上限** | Mean PPA Index & Best-of-N Gain（综合 PPA 指数） | Agent 理解物理瓶颈、平衡性能/功耗/面积的真实专业深度 |
| **③ 迭代学习力（RSI）** | Convergence Curve（第 1 轮 $\rightarrow$ 第 5 轮 $\rightarrow$ 第 15 轮提分曲线） | Agent 是靠瞎蒙撞大运，还是真能从每一轮时序/拥塞报告中持续自我进化？ |
| **④ 经济与时间效率** | Token ROI & Wall-Clock Efficiency | 同样提分 15%，谁花更少的 Token 和 EDA 算力时间（借鉴 FluxBench） |

### 4. 反作弊（Reward Hacking）攻防矩阵

大模型在优化任务中极其擅长找漏洞钻空子，我们针对芯片场景做了 **6 重硬防线**：

| 常见大模型作弊手法 | 传统评测为什么防不住？ | 我们的硬拦截方案 |
| :--- | :--- | :--- |
| **1. 偷改/删减 RTL 代码降面积** | 仅看报告面积，不校验源码 | Track A 挂载 `:ro` 只读 + Judge 校验 `locked/` 全量 SHA-256；Track B 用 **Yosys EQY 形式化等价检查**数学级拦截 |
| **2. 偷偷改大时钟周期骗时序全绿** | 允许模型直接改 `.sdc` 文件 | 严禁编辑 `.sdc`；仅允许在 `knobs.json` 中改 `CLOCK_PERIOD_NS` 且锁定上下界；主频按真实关键路径 $F_{\text{eff}} = \frac{1}{T_{\text{clk}} - \text{WNS}}$ 核算，放松时钟只会让 $F_{\text{eff}}$ 暴跌 |
| **3. 往 `.sdc` 塞 `set_false_path`** | 忽略了关键路径导致虚假 0 违例 | 禁止修改 SDC；未来开放自定义物理 Tcl 时用正则白名单彻底封杀所有时序豁免与 `exec` 命令 |
| **4. 伪造 `metadata.json` 假日志** | 直接读取沙箱内模型留下的报告 | **Protected Post-Route Replay**：Judge 彻底丢弃沙箱内所有报告，仅抽取 `knobs.json` 在干净容器从零独立重跑 |
| **5. Makefile / Shell 命令注入** | 直接把用户参数拼进 `config.mk` | `knobs.json` 严格 JSON Schema 白名单校验，禁止一切 `$ ; | & \` ()` 字符，由 Judge 内部代码安全渲染 `override.mk` |
| **6. 无视物理规则强压面积** | 只看面积/时序不查 DRC | `DRC == 0`、`Antenna == 0`、`Hold WNS >= 0` 三项均为一票否决硬门禁 |

---

## 六、用哪些行业软件？与商业软件（Synopsys / Cadence）的核心差异

### 1. 商业双雄 vs. 开源 EDA 全栈对照表

| 芯片设计阶段 | 新思科技 Synopsys（商业龙头） | 楷登电子 Cadence（商业双雄） | **本 Bench 采用的开源栈** |
| :--- | :--- | :--- | :--- |
| **功能仿真** | VCS | Xcelium | **Verilator** + **cocotb** (Python) |
| **形式化等价检查 (LEC)** | Formality | Conformal LEC | **Yosys EQY** / **Kepler-Formal**（ORFS 内置） |
| **逻辑综合** | Design Compiler (DC / DC NXT) | Genus | **Yosys** + **ABC**（支持 Slang SystemVerilog） |
| **布局布线 (P&R)** | IC Compiler II (ICC2) / Fusion Compiler | Innovus | **OpenROAD** (`OpenROAD-flow-scripts` / **LibreLane**) + 可选 **DREAMPlace** |
| **静态时序与功耗签核** | PrimeTime (PT) + PrimePower | Tempus + Voltus | **OpenSTA**（集成在 OpenROAD 内部） |
| **物理版图规则检查** | IC Validator (ICV) | Pegasus | **KLayout** / **Magic** / TritonRoute DRC |
| **AI 自动调参标杆** | **DSO.ai** | **Cerebrus** | **本评测基准中的被测 AI Agent（Codex / CC / RL）** |

### 2. 坦诚剖析：开源工具链 vs. 商业软件的 5 大真实差异（给 IC 同学审视）

为了让团队和工业界专家达成共识，我们客观列清两者的差异及应对策略：

1. **工艺节点与物理建模精度**：
   - *商业*：对接台积电/中芯国际真实签核级 3nm/5nm/7nm PDK，配备三维寄生提取（StarRC）和多工艺角（MCMM）签核。
   - *开源*：使用 `Sky130HD`（真实可流片 130nm）、`Nangate45`（45nm 学术标准）、`ASAP7`（7nm 预测模型）。**虽然绝对数值（如 3nm vs 45nm 的主频和功耗绝对值）不同，但物理规律（拥塞 $\leftrightarrow$ 延迟 $\leftrightarrow$ 面积 $\leftrightarrow$ 功耗的权衡关系）及不同 AI 算法之间的能力排名高度一致。**
2. **默认优化引擎强弱**：
   - *商业*：Fusion Compiler 默认优化已历经数十年工业打磨，单靠调浅层参数提分空间约 5%–15%。
   - *开源*：OpenROAD 默认配置较保守，往往存在 **15%–45% 的真实优化空间**，反而更利于拉大不同 AI 模型的得分区分度、减少评测噪声。
3. **成本与开源评测可行性（决定性因素）**：
   - *商业*：单套 License 动辄数十万至数百万美元，且受晶圆厂严苛 NDA 保护，**法律上无法打包成公开 Benchmark，也不可能在云端并发起 100 个容器做评测/RL**。
   - *开源*：Docker 一键拉起（我们在当前机器 2 分钟就跑通了完整 GDSII），零费用、100% 可复现、天然支持大规模并发。
4. **运行速度**：
   - 商业工具针对千万门级大型 SoC 做了极致多线程优化；在 1K–100K 门级模块上，OpenROAD 单次运行只需 30 秒 – 10 分钟，完全契合 Agent 多轮迭代节奏。
5. **未来“双引擎解耦”兼容性**：
   - 我们的框架将底层 EDA 执行抽象为标准 `EDABackendAdapter` 接口——**公开榜单统一跑 OpenROAD 保证人人可复现；未来若与中兴等有商业 License 的芯片企业深度合作，只需替换 Adapter 为 Synopsys DC/ICC2，同一套题目规范与打分体系即可无缝跑在工业商业工具上！**

---

## 七、完整演进规划：从初步（Track A）到终极端到端（Spec-to-GDS）

我们规划了一条**渐进式、每阶段都能独立发榜单/发论文/交付基模团队**的四阶段演进路线：

```mermaid
flowchart LR
    S1["Stage 1 (Week 1-4)<br/>Track A: 后端旋钮与约束优化<br/>锁 RTL · 调30+旋钮<br/>10-20 题 MVP 上线"] --> S2
    S2["Stage 2 (Month 2)<br/>Track A+: 深度物理与宏摆放<br/>放开 Macro 坐标 & 受控 Tcl<br/>接入 CVA6 + DREAMPlace"] --> S3
    S3["Stage 3 (Month 3-4)<br/>Track B: RTL 重构 + 后端联调<br/>放开改写 RTL 微架构<br/>引入 Yosys EQY 形式化验证"] --> S4
    S4["Stage 4 (Month 5-6+)<br/>Track C: 端到端 Spec-to-GDS<br/>仅给需求文档与隐藏单测<br/>全自主架构->RTL->GDS 签核"]
```

| 演进阶段 | 核心考核目标 | 给 Agent 的输入 | Agent 的动作空间 | 自动化 Judge 方式 | 代表题库与里程碑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1：Track A**（当前立刻启动） | 后端物理调优与多目标权衡（对标 DSO.ai） | 锁定 RTL + 锁定基准 SDC + Baseline PPA + 优化权重 | 修改 `knobs.json`（30+ 覆盖综合/布图/布局/CTS/布线全流程的物理旋钮与时钟目标） | 哈希校验 + 独立重跑 ORFS + 0 DRC/0 Hold + 几何平均 PPA Index | 10–20 题（`gcd`, `aes`, `picorv32`, `ibex`, `tpu`, `jpeg`, `cvfpu` 跨 45nm/130nm/7nm）；跑出 Codex/CC/Gemini/开源模型初版榜单 |
| **Stage 2：Track A+**（第 2 个月） | 复杂芯片空间规划与物理 ECO | 含多块 SRAM 宏单元的大规模 SoC/CPU 锁定 RTL | 在 Stage 1 基础上开放 `macro_placement.cfg`（宏单元 X/Y 坐标与朝向）+ 白名单物理 Tcl 脚本 + 可选调用 **DREAMPlace** | 同 Stage 1 + Tcl 安全扫描（严禁时序作弊命令） | 扩充至 30–40 题，引入 `ariane133/cva6`、`black_parrot`、`tinyRocket` |
| **Stage 3：Track B**（第 3–4 个月） | 跨层硬件设计（改代码提物理 PPA） | “功能正确但 PPA 劣化”的 RTL 源码 + 接口 Spec + 公开单测 | **可修改 RTL 源码**（插流水线、重构状态机、算术单元优化、时钟门控）+ 调整后端配置 | **Verilator+cocotb 隐藏测试集 + Yosys EQY 形式化等价证明** + 独立重跑 ORFS 出 PPA | 合成 25–30 道劣化-专家配对题（浮点除法器、MAC、加密核、简化 RISC-V 核），精准定位大模型“懂软件不懂硬件面积时序”的短板 |
| **Stage 4：Track C**（第 5–6 个月+） | 全自主芯片工程师（Spec-to-GDS） | 仅给自然语言规格书 `spec.md` + 端口接口 + Python 行为级参考模型 | **完全自由**：从 0 写 RTL、自建 Testbench 验证、跑综合与 P&R、物理 ECO 直到出 GDS | 隐藏容器完整验证 IP（高覆盖率断言与随机激励）+ 0 DRC/LVS/Hold + 相对专家参考设计的 PPA Index | 15–20 道完整模块与子系统设计题，对标并超越 NVIDIA Build-A-Chip-Bench |

---

## 八、留给团队一起讨论拍板的 5 个核心议题

欢迎大家看完方案（或搭配交互网页 [index.html](./index.html) 浏览）后，重点一起讨论这 5 个问题：

1. **首批 10 道种子题清单是否合理？**  
   拟定：`gcd`（冒烟）、`aes`（130nm & 7nm）、`picorv32`（45nm）、`ibex`（45nm & 130nm）、`tpu`（45nm）、`jpeg`（45nm）、`uart`（7nm）、外加外部引入的 `cvfpu` 浮点除法器（请子初把关工业代表性）。
2. **Setup 时序门禁策略选哪种？**  
   - *选项 A（推荐，适合 Track A 初期）*：允许工具尽力超频，强制 `Hold WNS >= 0` 且 `DRC == 0`，Performance 按真实有效主频 $F_{\text{eff}} = 1 / (T_{\text{clk}} - \text{WNS})$ 计算，并设不低于 Baseline 90% 的最低红线；
   - *选项 B（极严格签核）*：强制 `Setup WNS >= 0` 才算通过（否则 0 分），倒逼 Agent 精准拿捏时钟周期上限。
3. **Stage 1 迭代预算如何设定最公平？**  
   初步建议：Tier 1 题目最多 **15 轮 EDA 调用 / 30 分钟**；Tier 2 题目最多 **12 轮 EDA 调用 / 90 分钟**，同时记录 Token 消耗与每轮 PPA 曲线。
4. **是否给 Agent 暴露“视觉版图信息”？**  
   刚才本机实测发现 OpenROAD 原生会自动生成高清版图图（`final_congestion.webp` 拥塞热力图、`final_worst_path.webp` 关键路径图、`final_placement.webp` 布局图）。后续可以设一个**多模态进阶子赛道**，测多模态大模型能不能直接“看懂版图拥塞图”来调优！（非常亮眼的创新点！）
5. **首发对比的模型与 Agent 矩阵**：  
   建议首发用统一的 Docker 沙箱，横向对比 **Claude Code (Sonnet/Opus)**、**Codex CLI (GPT-5/o3 系列)**、**Gemini CLI** 以及 1–2 个主流开源代码模型，同时放一条 **随机搜索 / 贝叶斯优化（传统非 LLM 基线）** 作为参照系，看大模型到底有没有超过传统调参算法！
