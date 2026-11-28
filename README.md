# ChipRSI-Bench

面向 AI Agent（Codex / Claude Code / Gemini / RL）的开源芯片设计评测基准，首期聚焦 **Track A（后端物理实现与布局布线 PPA 优化，对标 Synopsys DSO.ai）**，基于 `OpenROAD-flow-scripts` + `Yosys` + Docker 构建，零昂贵硬件、完全可复现、强防作弊。

## 在线交互讲解网页 & 学术调研文档

- **在线讲解网站（GitHub Pages）**：https://lymdlut.github.io/ChipRSI-Bench/（含交互式芯片设计 6 步科普、**2023–2026 行业 8 大类 30+ 顶会工作可搜索学术调研图谱（含英伟达三代基准与 ORFS-Agent 深度审计）**、Codex/CC 5 轮 RSI 迭代演示器、本机 OpenROAD 实测芯片物理版图画廊、交互式 PPA Index 试算器及讨论清单）
- **行业全景学术调研底稿（Related Work）**：[`docs/RELATED_WORK_SURVEY.md`](docs/RELATED_WORK_SURVEY.md)（覆盖 8 大类 30+ 篇文献及精确 arXiv ID）
- **完整详细设计方案**：[`docs/BENCHMARK_DESIGN.md`](docs/BENCHMARK_DESIGN.md)

## 本地预览讲解网页

```bash
cd docs
python3 -m http.server 8088
# 浏览器打开 http://localhost:8088
```

## 仓库目录说明

```text
.
├── docs/
│   ├── index.html               # 零依赖简洁交互式讲解与调研网页（GitHub Pages 入口）
│   ├── RELATED_WORK_SURVEY.md   # 2023–2026 芯片 AI Benchmark 六大类全景调研与发 Paper 立意矩阵
│   ├── BENCHMARK_DESIGN.md      # 完整高可读评测体系、数据合成与四阶段演进方案
│   └── assets/                  # 本机 OpenROAD 实测生成的真实芯片物理版图 (.webp)
├── chip_bench/                  # Track A 评测核心框架（配置、数据结构、防作弊校验、PPA 打分器）
└── pyproject.toml               # Python 项目配置（零外部重依赖）
```
