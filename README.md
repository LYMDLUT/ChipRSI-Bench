# ChipRSI-Bench / P&R-AlgoBench

面向 AI Coding Agent 与强化学习的开源芯片物理设计评测基准。在完成覆盖 **2023–2026.12 共 9 大类、75+ 篇芯片 AI 论文与模型代际能力（Gen-0 → Gen-3）校准**后，核心主赛道升级为 **`P&R-AlgoBench`（v2.0 立项方案）**——**芯片物理设计领域的 KernelBench / AlphaEvolve**：

- **评测范式升维（从 `Tool-User` 到 `Solver-Builder`）**：不再停留于易被刷穿的外层静态超参调优，而是评测 Agent 直接阅读并改写开源工业物理设计求解器（`OpenROAD` / `DREAMPlace` / `CUGR 2.0`，含此前零 LLM 源码进化工作触碰的详细布线引擎 `TritonRoute`）的 **C++/CUDA 核心算法源码**；
- **120+ 开源真实物理实例与 `Seen → Unseen` 泛化裁判**：整合 `ORFS`（6 套工艺 67+ 组合）、`ChiPBench`（20 个含宏大核）、`ISPD 2026`（ASAP7 Multi-VT 至 **140 万实例** + PDN 阻挡）、`ISPD 2025`（4 大工业 SoC 至 **76.8 万线网**）、`ISPD 2018/2019`（至 **90 万单元**）与 `Open3DBench`（3D-IC），围绕 **6 大引擎模块构建 42 道 L1–L3 分级算法题**；
- **零商业授权门槛 + 强防作弊 + 适配 RL 后训练**：双容器断网隔离、源码修改白名单 `SHA-256` 校验、五重物理与逻辑等价硬门禁（`Kepler-Formal` KISSAT SAT / `Yosys EQY` LEC + 驱动完整性校验 + 0 重叠 + DRC/Hold + 双跑确定性与耗时上限），配合 Bazel 离线磁盘编译缓存实现 **单文件秒级断网增量重编**。
- **★ Phase 0 原型已实测跑通（[`pnr_algobench/`](pnr_algobench/README.md)）**：基于上游 `OpenROAD (93e80ffb)` 实测落地 **`DRT-L1-01`（`TritonRoute` 详细布线自适应拆线重布，`Seen 153.2 / Unseen 127.7`）** 与 **`RSZ-L2-01`（`Resizer` 多阈值漏电与多门裕量功耗回收，`Seen 106.5 / Unseen 101.7`）** 两道完整真题、6 个沙箱 CLI 工具、断网原版五重门禁裁判及 5 类红队作弊补丁 100% 拦截验证。

---

## 在线交互主页 & 核心文档导航

- **在线交互讲解与调研主页（GitHub Pages）**：https://lymdlut.github.io/ChipRSI-Bench/
  - 包含：`★ P&R-AlgoBench (v2.0)` 完整交互立项方案、芯片全流程 6 步科普、**9 大类 60 组芯片基准可检索卡片库（含 2026.12 模型代际定级筛选）**、P&R 7 大子阶段与 30+ 数据源谱系、本机 OpenROAD 实测物理版图画廊与 PPA 计分试算器。
- **★ 面向芯片专家的工程建造施工专页（Hy Design 极简专页）**：https://lymdlut.github.io/ChipRSI-Bench/build-guide.html（本地源码：[`docs/build-guide.html`](docs/build-guide.html)，涵盖零黑话导读、数据预处理、5 类合成数据 JSON 协议、评测底座改造、原版五重签核、7 类防 Hack 矩阵、轨迹分析与经费耗时交互测算器）
- **★ 核心立项设计方案（v2.0 主方案）**：[`docs/PNR_ALGOBENCH_PROPOSAL.md`](docs/PNR_ALGOBENCH_PROPOSAL.md)
- **P&R 全量 50+ 论文与 30+ 数据集/数据源谱系深挖**：[`docs/PNR_EXHAUSTIVE_SURVEY.md`](docs/PNR_EXHAUSTIVE_SURVEY.md)
- **全芯片领域 9 大类 60 组 Benchmark 全景调研与代际重评**：[`docs/RELATED_WORK_SURVEY.md`](docs/RELATED_WORK_SURVEY.md)
- **早期 Track A 外层参数调优原型方案（v1.0 存档）**：[`docs/BENCHMARK_DESIGN.md`](docs/BENCHMARK_DESIGN.md)

---

## 本地预览讲解网页

```bash
cd docs
python3 -m http.server 8088
# 浏览器打开 http://localhost:8088
```

## 仓库目录结构

```text
.
├── docs/
│   ├── index.html                  # 交互式立项方案与全景调研主页（GitHub Pages 入口）
│   ├── PNR_ALGOBENCH_PROPOSAL.md   # ★ v2.0 核心方案：P&R-AlgoBench 42 题与泛化裁判设计书
│   ├── PNR_EXHAUSTIVE_SURVEY.md    # 布局布线 50+ 篇工作与 6 大谱系 30+ 数据集源头摸底
│   ├── RELATED_WORK_SURVEY.md      # 2023–2026.12 全芯片 9 大类 60 组基准调研与代际重评
│   ├── BENCHMARK_DESIGN.md         # v1.0 Track A 早期参数调优原型设计存档
│   └── assets/                     # 本机 OpenROAD 实测生成的真实芯片物理版图 (.webp)
├── pnr_algobench/                  # ★ Phase 0 实测原型：2 道 C++ 真题、6 命令沙箱 CLI、断网五重门禁裁判与 5 项防 Hack 验证
├── chip_bench/                     # 早期 Track A 评测沙箱核心骨架存档
└── pyproject.toml                  # Python 项目配置（零外部重依赖）
```
