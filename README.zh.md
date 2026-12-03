# Personal Skills

这是一个面向 AI 辅助学习、研究和生物信息工作的个人 skills 仓库。每个 skill 都尽量保持小而可组合，方便后续扩展和改造。

[English](./README.md) | 简体中文

## 包含内容

- `skills/minimal-knowledge-set-learning/SKILL.md` - 通用学习方法：用最小知识集快速进入新领域。
- `skills/bioinformatics-dev-assistant/SKILL.md` - 面向开发者的小型生物信息脚本工具集。
- `skills/bioinformatics-agent-guidelines/SKILL.md` - 面向 AI 辅助生物信息分析的可复现性准则。
- `skills/chinese_cloud_drives/SKILL.md` - 连通 115、阿里云盘和百度网盘：走各自能用的非官方路线，凭证只留本地，并给每个网盘建一份 README 索引。
- `skills/orca-agent-triage/SKILL.md` - 把不回话或报错的 Orca bot/agent 修回在线：分层定位加三类实战修法；并附可复用的 CLI agent 接入经验（腾讯 WorkBuddy/CodeBuddy 抽独立 CLI、Qoder CLI、dsh+ dsh-TUI），以及 OpenClaw 与豆包无法直接接入的原因和备选路线。
- `.claude-plugin/plugin.json` - 兼容 Claude Code 风格 skill 加载的插件元数据。
- `scripts/list-skills.sh` - 列出仓库里的 skills。
- `scripts/link-skills.sh` - 把 skills 用符号链接安装到本地智能体目录。

## Skills

### minimal-knowledge-set-learning

当你想学习一门新技能、一个新领域、一个工具、一篇论文方向或一套知识体系时使用。它会先找出既核心又常用的最小知识集，帮助你深刻理解，再把其他知识做边界性掌握，最后设计一个有真实反馈的任务。

```text
Use $minimal-knowledge-set-learning to help me learn Bayesian statistics in 14 days.
```

### bioinformatics-dev-assistant

当你需要快速完成小型、可脚本化的生物信息开发任务时使用：从 NCBI 获取序列、计算 FASTA GC 含量、翻译 CDS、两两序列比对、FASTA/FASTQ/GenBank/CSV/TSV 格式转换，以及表达矩阵摘要统计。

```text
Use $bioinformatics-dev-assistant to compute GC content for this FASTA file.
```

### bioinformatics-agent-guidelines

在规划、编码、审查或调试生物信息任务时使用。它会提醒智能体检查数据来源、元数据、统计设计、流程复现性和证据质量，避免 genome build、注释版本、样本分组、批次效应等生物信息常见错误被悄悄带进结果。

```text
Use $bioinformatics-agent-guidelines to design a reproducible RNA-seq analysis plan.
```

### chinese_cloud_drives

需要连通 115、阿里云盘或百度网盘，或者给其中一个网盘做索引时使用。它会为每个网盘选一条能用的非官方路线（115 用 cookie + 115driver、阿里云盘用网页版 refresh_token、百度默认用 BDUSS、备选 OAuth），凭证只留本地，并给每个网盘建一份 README 索引。

```text
Use $chinese_cloud_drives to connect my Baidu Netdisk and build a README index for it.
```

### orca-agent-triage

两大部分，全文中文。排障：当某个 Orca 管理的 bot/agent 突然不回话或报错时使用——按三层定位故障（终端会话阵亡 / CLI 配置 / 网络与供应商），先用日志钉死时间线，再对每一类给出实战验证过的修法（被墙直连上 Clash TUN、额度耗尽在 `opencode.jsonc` 加改名后的自定义 provider、GLM HTTP 400 code 1210 调 `reasoning_effort`）。接入：可复用的 CLI agent 接入经验（腾讯 WorkBuddy/CodeBuddy 抽独立 CLI、Qoder CLI、dsh+ dsh-TUI），以及 OpenClaw 和豆包无法直接接入的原因与备选路线。

```text
Use $orca-agent-triage to find out why my opencode bot stopped answering.
```

## 安装

### 方式 A：发布到 GitHub 后用 skills.sh

把这个仓库推送到 GitHub 后，可以这样安装：

```bash
npx skills@latest add <your-github-username>/skills
```

提示选择时选中你需要的 skills。

### 方式 B：本地链接到 Codex 或 Claude

在仓库根目录运行：

```bash
./scripts/link-skills.sh codex
```

Claude Code 使用：

```bash
./scripts/link-skills.sh claude
```

也可以传入自定义目标目录：

```bash
./scripts/link-skills.sh "$HOME/.my-agent/skills"
```

## 开发和部署策略

这个仓库采用小而可组合的 skill 架构：

- 每个 skill 单独放在 `skills/` 下；
- `SKILL.md` 保持简洁，重点写流程和行为准则；
- 详细检查清单放到 `references/`，需要时再加载；
- 脚本保持确定性，尽量无需加载大段上下文即可运行；
- 用插件元数据和本地符号链接脚本支持部署；
- 一次增加一个 skill，并用真实提示词验证后再扩展。

## 发布检查清单

1. 安装或使用方式变化时更新 `README.md` 和 `README.zh.md`。
2. 运行 `./scripts/list-skills.sh`。
3. 用你偏好的 skill 校验器检查每个 `SKILL.md`。
4. 提交并推送到 GitHub。
5. 用 `npx skills@latest add <your-github-username>/skills` 安装。

## 许可证

MIT
