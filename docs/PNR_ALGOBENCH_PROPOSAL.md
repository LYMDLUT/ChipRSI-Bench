# P&R-AlgoBench 立项设计方案：面向芯片布局布线底层求解器的算法源码进化与跨规模泛化基准

> **项目代号**：`P&R-AlgoBench`（`ChipRSI-Bench` 核心主赛道 v2.0 升级方案）  
> **一句话定位**：**芯片物理设计领域的 KernelBench / AlphaEvolve** —— 评测 AI Coding Agent 阅读并改写开源布局布线核心引擎（`OpenROAD` / `DREAMPlace` / `CUGR 2.0`）的 C++/CUDA 算法源码，并通过 **`Seen` 中小电路快迭代 → `Unseen` 百万门工业赛题（`ISPD 2025/2026/2019`）与跨工艺零样本泛化** 验收真实 PPA、DRC 与求解效率提升。  
> **目标顶会**：NeurIPS (Datasets & Benchmarks) / ICLR / ICML 或 DAC / ICCAD  
> **配套调研**：[`RELATED_WORK_SURVEY.md`](./RELATED_WORK_SURVEY.md)（全芯片 9 大类 60 组基准代际重评）｜[`PNR_EXHAUSTIVE_SURVEY.md`](./PNR_EXHAUSTIVE_SURVEY.md)（P&R 50+ 篇工作与 30+ 数据集源头摸底）

---

## 一、为什么要从“外层调参”升维到“底层求解器源码进化”？

基于截至 **2026 年 12 月** 对全行业 75+ 篇芯片 AI 论文与当代旗舰模型（Gen-3：`Claude Opus 5.5`、`Claude Fable 5.2`、`GPT-6.2 Astra`、`Gemini 4`、`Kimi K3.1 Pro`）的系统性重评，芯片评测领域已出现三个明确拐点：

1. **单模块代码生成与单点已知问题精调迅速趋于饱和**：
   - 前端单模块 RTL 生成（`VerilogEval` 92%–97%）、给定报错报告修复仓库已知 Bug（`HWE-Bench` v1.1 达 92.6%、`CVDP Heavy` 修正坏单测后达 99%）均已被当代 Coding Agent 攻克；
   - 在边界封闭、规模较小（数千至数万门）且给定充足迭代时间的单电路优化任务上，当代旗舰模型已具备接近资深工程师的单实例暴力微调能力。
2. **后端“外层静态参数调优”与“版图多边形修补”已成红海**：
   - 2025–2026 年已密集出现 `ORFS-Agent`、`PostEDA-Bench`、`PDAgent-Bench`、`AgenticPD`、`OpenLayout-Bench`（外层 Tcl/超参调优）以及 `DAC26_DRC`、`EvoDRC`、`AgentDRC`（KLayout 局部多边形修补）；
   - 外层调参受限于 EDA 工具暴露的静态旋钮上限，无法修复求解器内部启发式缺陷；局部修多边形面对高密度大芯片成千上万个设计规则违例（DRV）时更无法治本。
3. **底层求解器 C++/CUDA 算法源码进化刚刚萌芽，存在巨大基准空白**：
   - 2025–2026 年仅出现 5 篇单点探路方法论文（`2504.17801` 进化 `DREAMPlace`、`AuDoPEDA` 改写 `OpenROAD GPL/DPO/RSZ`、`GR-Evolve` 进化 `FastRoute/CUGR`、`OrderPlace` 进化宏排序、`MacroAgent` 设计宏合法化轮廓算法），证明**改底层算法源码的物理收益远超外层调参**；
   - **三大空白**：① 全球尚无统一的仓库级物理求解器源码进化 Benchmark；② 现有工作（如 `GR-Evolve`）普遍针对单一电路长时过拟合进化，缺乏 **`Seen → Unseen` 跨规模/跨工艺泛化验收**；③ 占后端运行时间 **50%–80%** 的核心瓶颈——**详细布线引擎 `TritonRoute`（`src/drt`）至今 0 篇 LLM 源码进化工作触碰**。

---

## 二、四大核心创新点（直击 AI 顶会与 EDA 顶会审稿标准）

| 创新维度 | 具体设计 | 解决的核心痛点 |
| :--- | :--- | :--- |
| **1. 范式跃迁：从 `Tool-User` 到 `Solver-Builder`** | 不考“调 `config.mk` 标量”，而是考察 Agent 阅读数十万行工业级 C++/CUDA 求解器源码，设计新的代价函数、预条件子、局部交换器与迷宫寻路启发式 | 摆脱静态超参天花板，直击大模型科学算法发现与递归自我改进（RSI）核心议题 |
| **2. 领域首发：纳入详细布线 `TritonRoute` 与 3D-IC** | 首次将 `OpenROAD TritonRoute`（动态违例惩罚调度、Worker Box 拆线重布、过孔拥塞规避）及 `Open3DBench` 双层 3D 布线崩溃修复纳入标准评测 | 攻克后端最耗时（50%–80%）、工业流片最痛的“最后一公里”原生收敛难题 |
| **3. 科学诊断：量化 `Seen 特化 vs Unseen 泛化` 鸿沟** | 每道题同步评测 `Seen` 中小开发电路增益与 `Unseen` 隐藏百万门工业电路（`ISPD 2025/2026/2019` + 跨工艺 `N45→ASAP7`）零样本迁移增益 | 精准揭露前沿大模型“硬编码电路规模阈值导致跨分布性能崩盘/超时”的关键缺陷 |
| **4. 永不饱和 + 秒级编译的 RL 友好底座** | 以官方默认引擎为 `1.0×` 基准衡量连续物理改进率（无 100% 封顶）；借助 `ccache + ninja` 实现 **5–15 秒增量 C++ 编译** | 既能长期区分 Gen-3 / Gen-4 旗舰，又能直接作为低成本 **LLM RL 后训练与代码进化环境** |

---

## 三、数据底座与 `Seen → Unseen` 泛化矩阵（120+ 开源实例 · 1K 至 140 万门）

在 `P&R-AlgoBench` 中，**题目（Task）切分在“求解器算法瓶颈”维度（42 题），而公开物理电路库构成跨规模、跨工艺的多维验证矩阵**。全部数据 **100% 开源合法、无需商业授权**，现成覆盖 **120+ 个「电路 × 工艺 × 约束」实例**：

### 3.1 六大开源真实电路与顶会赛题底座清单

1. **`OpenROAD-flow-scripts (ORFS)` 官方多工艺库**（本机镜像已内置验证）：覆盖 `Nangate45`（19 设计）、`ASAP7 7nm`（22 设计）、`Sky130HD/HS`（12 设计）、`GF180`（7 设计）、`IHP-SG13G2`（7 设计），共 **67+ 组合**（从千门级 `gcd/aes` 到十万门级 `ariane133/black_parrot/bp_quad/cva6/coralnpu/mempool_group`）。
2. **`ChiPBench` 含宏端到端套件**（USTC, NeurIPS'24）：**20 个完整 RTL-to-GDS 含宏设计**（2.6 万～42.7 万单元，10～136 个硬宏，含多核 RISC-V、GPU、`isa_npu` 42.7 万单元 NPU）。
3. **`ISPD 2026 Contest` 布局后缓冲与 Sizing 套件**（UCSD/复旦/POSTECH）：**8 公开 + 4 隐藏共 12 个实例**（`ASAP7 7.5T Multi-VT`，1.5 万～**140 万实例**，含固定宏、**真实供电网 PDN 阻挡**、全局布线轨道上限与官方等价性/物理评分脚本，已全部开放下载）。
4. **`ISPD 2025 Contest` 性能驱动大规模全局布线套件**（NVIDIA + OpenROAD）：**4 大开源工业 SoC 家族**（`Ariane` 10.6 万线网、`NVDLA` 13.6 万线网、`Mempool` 15.8 万线网、`BSG_CHIP` **76.8 万线网**），提供完整 `LEF/DEF/LIB/SDC` 接入 OpenROAD 评估真实 WNS/TNS 与功耗。
5. **`ISPD 2018 & ISPD 2019` 初始详细布线套件**：**20 个工业级 LEF/DEF + `.guide` 实例**（最高 `ispd19_test10` 达 **90 万标准单元 / 89.5 万线网 / 16 宏**，含多重曝光与复杂间距规则）。
6. **`Open3DBench v1.1` 双层堆叠 3D-IC 套件**（NJU LAMDA）：**13 个 `NanGate45_3D` 实例**（覆盖 Memory-on-Logic 与 Logic-on-Logic，传统 2D 布线器在其上高频触发 `DRT Fail`）。

### 3.2 各引擎 `Seen` 开发集与 `Unseen` 隐藏终审集切分表

| 求解器引擎模块 | `Seen` 开发集（Agent 沙箱可见，单次 20–90s） | `Unseen` 隐藏终审集（Judge 离线零样本重跑） | 跨工艺泛化测试（Cross-PDK） |
| :--- | :--- | :--- | :--- |
| **M1 宏规划与合法化** | `ORFS/N45`: `bp_fe_top`, `swerv_wrapper` | `ChiPBench`: `ariane136`, `bp68`, `vga_lcd`, `mor1kx` | `Nangate45 → ASAP7` (`riscv32i-mock-sram`) |
| **M2 全局布局 (`gpl` / `DREAMPlace`)** | `ORFS/N45`: `aes`, `ibex`, `jpeg`, `swerv` + `ISPD05 adaptec1` | `ChiPBench`: `bp` (307K), `isa_npu` (427K), `ariane133` + `ISPD 2015` LEF/DEF | `Nangate45 → ASAP7` (`ethmac`, `coralnpu`, `tpu`) |
| **M3 详细布局 (`dpo`)** | `ORFS/N45 & ASAP7`: `aes`, `ibex`, `jpeg`, `picorv32` | `ORFS/ASAP7`: `cva6`, `swerv_wrapper`, `ethmac_lvt` + `ISPD 2015` 围栏约束集 | `Nangate45 → ASAP7 / Sky130HD` (`microwatt`) |
| **M4 缓冲 / Sizing / CTS (`rsz` / `cts`)** | `ISPD 2026` 基础公开子集：`aes_cipher_top`, `jpeg_encoder` | **`ISPD 2026` 软阻挡 `_v2` + 4 隐藏百万门实例** (`ariane_h1/h2`, `bsg_chip_h1/h2`, 至 140 万门) | `ASAP7 Multi-VT → Nangate45 / IHP-SG13G2` |
| **M5 全局布线 (`grt` / `CUGR 2.0`)** | `ORFS/N45`: `aes`, `ibex`, `jpeg` + `ICCAD 2019` 小题 | **`ISPD 2025` 工业 SoC** (`Ariane`, `NVDLA`, `Mempool`, `BSG_CHIP` 76.8 万网) | `Nangate45 → ASAP7` (`cva6`, `tpu`) |
| **M6 详细布线 (`drt`) & 跨阶段/3D** | `ISPD 2018` (`test1–3`) + 高密度 `ORFS/ASAP7` (`aes/ibex` Util 75%) | **`ISPD 2018` (`test8–10`) + `ISPD 2019` (`test1–10`, 90 万门)** + `Open3DBench` 3D 集 | `45nm/32nm ISPD → ASAP7 7nm` 残余 DRV 压力集 |

---

## 四、42 道算法任务体系设计：6 大模块 × 三阶难度阶梯

为避免“全员 95+ 饱和”或“全员 0 分无梯度”，42 道任务按代码介入复杂度与物理耦合范围划分为 **L1 / L2 / L3 三级阶梯**：

### 4.1 难度阶梯定义

* **Tier L1 · 动态代价调度与优先级启发式（12 题）**
  * **任务特征**：限定修改单个 `.cpp` 文件内的 1–2 个代价计算或排序函数（约 30–150 行代码），数据结构不变。
  * **代表例子**：
    1. `DRT-L1-01`：改写 `TritonRoute` (`src/drt`) 拆线重布迭代中的静态惩罚表（`drcCost / markerCost / fixedShapeCost / markerDecay`），根据前序迭代 DRV 下降斜率自适应调节；
    2. `RSZ-L1-02`：改写 `Resizer` (`src/rsz`) 漏电/动态功耗回收中的候选单元全局优先级打分函数（综合时序裕量 Slack、扇出电容与阈值电压档位）；
    3. `MPL-L1-03`：改写宏摆放序列生成器，融合宏面积、跨宏总线权重与边界亲和度。
* **Tier L2 · 核心物理感知数据结构与局部搜索重构（20 题）**
  * **任务特征**：允许修改同一子引擎下 1–3 个关联 `.cpp/.h/.cu` 文件，需引入新的局部空间统计量（如引脚密度网格、RUDY 拥塞图、时序关键度权重）并严控百万门下的算法复杂度 $O(N \log N)$ 与多线程确定性。
  * **代表例子**：
    1. `DPO-L2-01`：在 `OpenDP/DPO` (`src/dpo`) 全局/局部单元交换器中引入局部引脚密度（Pin Density）与路由轨道占用惩罚，在不退化 WNS 的前提下降低详细布线后真实线长与 DRV；
    2. `GPL-L2-02`：在 `RePlAce` (`src/gpl`) 或 `DREAMPlace` 中设计时序与拥塞双重感知的自适应密度膨胀（Cell Inflation）与 Nesterov 步长预条件子；
    3. `RSZ-L2-03`：面向 `ISPD 2026` 供电网（PDN）阻挡与轨道上限约束，重构 `Resizer` 的负载聚类缓冲器插入树与 Multi-VT 协同降功耗算法；
    4. `GRT-L2-04`：在 `FastRoute 4.1` (`src/grt`) 或 `CUGR 2.0` 中实现长短网分离的多分辨率 3D 稀疏迷宫图与拥塞历史脉冲重布策略；
    5. `DRT-L2-05`：重构 `TritonRoute` Worker Box 内部拆线重布的网表顺序与非默认过孔（Via）代价选择机制，加速高密度区域收敛。
* **Tier L3 · 跨引擎协同进化与高密度 / 3D-IC 极限收敛（10 题）**
  * **任务特征**：锁死严苛面积利用率（70%–85% 含硬宏与 PDN 阻挡）或双层 3D-IC 堆叠结构（默认引擎残余数千 DRV 甚至崩溃），允许同时修改 2–3 个上下游引擎源码文件实现跨阶段协同。
  * **代表例子**：
    1. `CO-L3-01`：协同修改 `DPO`（细布局局部打散）+ `FastRoute`（分区域层容量分配）+ `TritonRoute`（动态违例代价），攻克高利用率 `ASAP7` 含宏核的数千 DRV 原生清零；
    2. `3D-L3-02`：针对 `Open3DBench` 双层堆叠非单调金属层电阻/容量分布，协同改进 `grt` 层分配与 `drt` 跨层混合键合过孔（HBT）寻路策略，消除 `DRT Fail`。

### 4.2 六大模块题目分布总表

| 模块编号与名称 | 底层代码库与路径 | L1 题数 | L2 题数 | L3 题数 | 小计 | 主要验收物理目标 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **M1 宏规划与合法化** | `OpenROAD src/mpl` + Python 合法化框架 | 2 | 2 | 0 | **4** | 布线后真实 TNS/WNS、通道拥塞、0 宏重叠 |
| **M2 全局布局 (GP)** | `OpenROAD src/gpl` (`RePlAce`) + `DREAMPlace` | 2 | 4 | 2 | **8** | 布线后线长 rWL、拥塞溢出、GPU/CPU 求解耗时 |
| **M3 详细布局 (DP)** | `OpenROAD src/dpo` (`OpenDP`) | 2 | 4 | 1 | **7** | 详细布线后 rWL、残余 DRV、最大位移合法性 |
| **M4 缓冲 / Sizing / CTS** | `OpenROAD src/rsz` + `src/cts` (`TritonCTS`) | 2 | 5 | 1 | **8** | WNS/TNS、总功耗（动态+漏电）、ERC、时钟偏斜 |
| **M5 全局布线 (GR)** | `OpenROAD src/grt` (`FastRoute`) + `CUGR 2.0` | 2 | 3 | 2 | **7** | 0 Overflow、寄生提取后真实 WNS/功耗、下游 DR 线长 |
| **M6 详细布线 & 3D 协同** | `OpenROAD src/drt` (`TritonRoute`) + 跨模块 | 2 | 2 | 4 | **8** | **残余 DRV 削减率 / 0 DRC**、详细布线提速比、过孔数 |
| **合计** | **全开源 C++17 / CUDA 代码栈** | **12** | **20** | **10** | **42** | **全链路硬门禁 + 相对默认基线连续物理增益** |

---

## 五、隔离评测架构、防作弊规范与双轨计分体系

### 5.1 双角色断网容器与秒级增量编译

```text
┌─────────────────────────────────────────────┐       只提交单一冻结 Git Patch
│  Agent Sandbox Container (断网隔离)          │      (SHA-256 签名 + 文件范围白名单)
│  • 预装 OpenROAD / DREAMPlace 源码 + ccache  │ ───────────────────────────────────► ┌──────────────────────────────────────────────┐
│  • 增量编译 `ninja openroad` 仅需 5–15 秒    │                                      │  Offline Verifier Container (独立纯净重跑)    │
│  • 仅挂载 Seen 中小开发电路（自由剖析/自检）  │ ◄─────────────────────────────────── │  • 重置干净源码树，校验修改文件白名单与哈希   │
│  • 计时器仅累计 Agent 有效工作时间            │       仅返回：合规状态 + Seen 总分     │  • 独立编译二进制，严禁读取沙箱任何中间产物   │
└─────────────────────────────────────────────┘      （绝不泄露 Unseen 电路与日志）     │  • 依次重跑 Seen 集 + Unseen 百万门隐藏集     │
                                                                                      └──────────────────────────────────────────────┘
```

### 5.2 六重防作弊与工程可靠性护栏

1. **源码修改白名单锁死（File-Scope Whitelist）**：每道题在 `task_spec.json` 中显式声明允许修改的 1–3 个源码文件路径；Verifier 先对整棵源码树做干净重置，仅应用白名单内的 diff——任何触碰 `OpenSTA` 计时器、DRC 检查器、`.sdc/.lef/.lib` 约束或评测脚本的补丁直接判不合规。
2. **五道物理与逻辑硬门禁（Hard Validity Gates）**：
   - **编译与确定性门禁**：`-Wall` 编译通过，固定随机种子与线程数下两次运行输出一致，无内存越界崩溃；
   - **逻辑等价门禁（LEC）**：凡涉及网表结构改动（如 `Resizer` 插缓冲/换单元），必须通过 `Yosys EQY` / 官方等价性检查脚本验证与原网表 100% 布尔等价；
   - **几何合法性门禁**：`check_placement` 零重叠、满足围栏（Fence）、供电网（PDN）阻挡与最大位移上限；
   - **物理签核门禁**：Hold 时序不劣化、ERC 零违例、DRC 违例数不高于门禁阈值（常规题要求 `DRC = 0`；高密度极限消违例题要求连通性 100% 保持且不引入新短路）；
   - **运行耗时与内存硬上限**：求解耗时不得超过官方默认基线的 `2.0×`（提速类题目要求 `<1.0×`），防止靠暴力穷举换指标。
3. **单补丁原子溯源（Single-Patch Traceability）**：多轮迭代中（如 `r0 → r3`），最终成绩的所有子指标必须来自**同一份 SHA-256 锁定的源码补丁**在全部测试电路上的完整运行，严禁跨轮次或跨电路拼凑最优分（即禁止“为电路 A 交补丁 1、为电路 B 交补丁 2”）。
4. **反硬编码泛化检验（Anti-Hardcoding via Unseen Suites）**：若 Agent 在 C++ 源码中通过电路名、特定单元数阈值或特定宏坐标硬编码作弊，在 `Unseen` 隐藏大电路与跨工艺测试集上会立即失效或劣化，直接反映在泛化分暴跌上。
5. **黑盒回执机制**：多轮提交期间，独立 Verifier **只向 Agent 返回合规状态与 `Seen` 综合得分**，绝不泄露 `Unseen` 电路名称、报错日志或内部权重，迫使 Agent 在自己的沙箱内编写性能剖析（Profiling）与物理自检测试。
6. **基础设施故障剥离（Zero Fake Zeros）**：容器 OOM、宿主机 IO 抖动或超时队列异常统一标记为 `INFRA_ERROR` 重试，绝不静默折算为模型 0 分。

### 5.3 双轨对数锚定评分公式

对每道任务 $t$ 中的任意测试电路 $c$，设默认未修改引擎的物理指标为 $M_i^{\text{base}}(c)$，Agent 修改后引擎的指标为 $M_i^{\text{agent}}(c)$。任一硬门禁未通过时该电路记重罚或本轮判 0 分；全部硬门禁通过后，按**对数相对改进率**计算无封顶增益分（以默认引擎 = `100.0` 分为锚点）：

$$\text{Score}(t, c) = 100 + \lambda \sum_{i} w_i \cdot s_i \ln \left( \frac{M_i^{\text{agent}}(c)}{M_i^{\text{base}}(c)} \right)$$

其中 $s_i \in \{+1, -1\}$ 表示指标方向（如 Fmax 取 $+1$，线长 rWL、总功耗 Power、残余 DRV+1、求解耗时 Runtime 取 $-1$），$\sum w_i = 1$。最终每道题同时报告三项核心指标：
1. **`Seen Score`**：开发集几何平均得分（衡量定向算法优化能力）；
2. **`Unseen Score`（主榜单排名依据）**：隐藏百万门工业电路与跨工艺电路的平均得分（衡量**真正通用的物理算法发现能力**）；
3. **`Generalization Retention`（泛化保持率）**：$(\text{Unseen Score} - 100) / (\text{Seen Score} - 100)$，直接量化模型的过拟合程度。

---

## 六、论文实验矩阵与预期核心贡献

1. **评测对象覆盖三类范式**：
   - **前沿通用 Coding Agent**：`Claude Code` / `Codex CLI` 等搭载 Gen-3 旗舰模型（`Claude Opus 5.5`、`Fable 5.2`、`GPT-6.2 Astra`、`Gemini 4`、`Kimi K3.1 Pro`、`DeepSeek V4.1`）及主流开源代码模型；
   - **进化编码框架**：`OpenEvolve` / MAP-Elites 岛屿进化搜索接入开源与闭源模型；
   - **对照基线**：不改源码的外层贝叶斯调参（`OR-AutoTuner`）与 `ORFS-Agent`（直接量化“改底层 C++ 算法 vs 调外层静态参数”的天花板差距）。
2. **三大预期实验洞察（Paper Headlines）**：
   - **洞察 1**：在百万门强约束工业电路上，成功进化的底层 C++ 算法补丁可突破外层静态超参调优的帕累托上限，尤其在空白领域 `TritonRoute` 详细布线收敛与 `ISPD 2026` 多阈值功耗优化上取得显著加速与降耗；
   - **洞察 2**：揭示当代 Gen-3 旗舰显著的 **`Seen → Unseen` 算法泛化断层**（小电路提分补丁在大电路上出现复杂度退化、局部拥塞转移或跨工艺失效）；
   - **洞察 3**：验证多模态物理反馈（提供版图拥塞/关键路径渲染图 vs 纯文本日志）与质量-多样性（Quality-Diversity）进化档案对跳出局部最优算法的真实增益。

---

## 七、分阶段执行路线图（从 3 天极简探针到顶会开源发布）

| 阶段 | 时间周期 | 里程碑目标与交付物 |
| :--- | :--- | :--- |
| **Phase 0 · 可行性探针（MVP Spike）** | **第 1 周（2–3 天）** | 在本机 64 核服务器构建 `OpenROAD + ccache + ninja` 秒级增量编译基础镜像（验证单文件重编译 `<15s`）；打通 **3 道种子样题**（`DRT-L1-01` `TritonRoute` 动态惩罚调度、`DPO-L2-01` 拥塞感知交换、`RSZ-L2-03` `ISPD 2026` 缓冲/功耗优化），跑出首批前沿模型 `Seen vs Unseen` 实测数据 |
| **Phase 1 · 核心集与自动裁判上线** | **第 2–4 周** | 扩展至 **20 道** OpenROAD 核心算法题；完整接入 `ISPD 2026`、`ISPD 2025`、`ISPD 2019` 与 `ChiPBench` 离线 Verifier 容器、文件范围白名单校验与等价检查流水线 |
| **Phase 2 · 全量 42 题与多框架评测** | **第 5–8 周** | 补齐 `DREAMPlace` CUDA 题、L3 跨引擎协同题与 `Open3DBench` 3D-IC 题（共 **42 题**）；完成 6–8 款前沿模型 × 多 Agent/进化框架全量跑分与消融实验 |
| **Phase 3 · 论文定稿与后续方法联动** | **第 9–12 周** | 完成顶会论文撰写，开源 `P&R-AlgoBench` 评测套件、Docker 镜像与在线排行榜；同时基于该高速开源环境启动第二篇 **LLM RL / QD 代码进化方法论文** |
