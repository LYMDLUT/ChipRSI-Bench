# ChipRSI-Bench

面向 AI Agent（Codex / Claude Code / Gemini / RL）的开源芯片设计评测基准，首期聚焦 **Track A（后端物理实现与布局布线 PPA 优化，对标 Synopsys DSO.ai）**，基于 `OpenROAD-flow-scripts` + `Yosys` + Docker 构建，零昂贵硬件、完全可复现、强防作弊。

## 快速阅读与团队讨论

- **完整详细设计方案**：[`docs/BENCHMARK_DESIGN.md`](docs/BENCHMARK_DESIGN.md)
- **简洁交互式讲解网页**：[`docs/index.html`](docs/index.html)（含交互式芯片设计 6 步科普、Codex/CC 5 轮 RSI 迭代演示器、本机 OpenROAD 实测芯片物理版图画廊、交互式 PPA Index 试算器及讨论议题清单）

> 提示：在 GitHub 仓库的 **Settings → Pages** 中将 Source 设为 `Deploy from a branch`，Branch 选择 `main` / `/docs`，即可一键生成在线讲解网页链接发给同学直接点开浏览！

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
│   ├── index.html              # 零依赖简洁交互式讲解网页（可直接作为 GitHub Pages 发布）
│   ├── BENCHMARK_DESIGN.md     # 完整高可读评测体系与演进方案文档
│   └── assets/                 # 本机 OpenROAD 实测生成的真实芯片物理版图 (.webp)
├── chip_bench/                 # Track A 评测核心框架（配置、数据结构、防作弊校验、PPA 打分器）
└── pyproject.toml              # Python 项目配置（零外部重依赖）
```
