# Personal Skills

A personal skills repository for AI-assisted learning, research, and
bioinformatics work. Skills are kept small, composable, and easy to adapt.

English | [简体中文](./README.zh.md)

## What Is Included

- `skills/minimal-knowledge-set-learning/SKILL.md` - a general learning method for quickly entering a new field through a minimum knowledge set.
- `skills/bioinformatics-dev-assistant/SKILL.md` - lightweight scripts for common bioinformatics developer tasks.
- `skills/bioinformatics-agent-guidelines/SKILL.md` - guardrails for reproducible AI-assisted bioinformatics analysis.
- `skills/chinese_cloud_drives/SKILL.md` - connect 115, Aliyun Drive and Baidu Netdisk through their working unofficial routes, keep every credential local, and build a README index for each drive.
- `skills/orca-agent-triage/SKILL.md` - bring silent or erroring Orca bots/agents back online (layered triage with proven fixes), plus the machine's agent roster and onboarding experiences (WorkBuddy/CodeBuddy, Qoder CLI, dsh-TUI) and why 小龙虾 (OpenClaw) and 豆包 cannot join directly, with their workarounds. Written in Chinese.
- `.claude-plugin/plugin.json` - plugin metadata for Claude Code style skill loading.
- `scripts/list-skills.sh` - lists skills in this repository.
- `scripts/link-skills.sh` - symlinks skills into a local agent skill directory.

## Skills

### minimal-knowledge-set-learning

Use this when learning a new skill, field, tool, paper area, or body of
knowledge. It identifies the small set of concepts that are both core and
common, teaches them deeply, boundary-maps the rest, and then designs a real
task for feedback.

```text
Use $minimal-knowledge-set-learning to help me learn Bayesian statistics in 14 days.
```

### bioinformatics-dev-assistant

Use this for small, scriptable bioinformatics tasks: fetching NCBI sequences,
computing GC content, translating coding sequences, pairwise alignment, file
format conversion, and expression-matrix summaries.

```text
Use $bioinformatics-dev-assistant to compute GC content for this FASTA file.
```

### bioinformatics-agent-guidelines

Use this when planning, coding, reviewing, or debugging bioinformatics work.
It adds bioinformatics-specific checks for provenance, metadata, statistical
design, workflow reproducibility, and evidence quality.

```text
Use $bioinformatics-agent-guidelines to design a reproducible RNA-seq analysis plan.
```

### chinese_cloud_drives

Use this when connecting 115, Aliyun Drive or Baidu Netdisk, or when indexing one of these drives. It picks the working unofficial route for each drive (115 cookie + 115driver, Aliyun web refresh token, Baidu BDUSS with OAuth fallback), keeps every credential local, and builds a README index per drive.

```text
Use $chinese_cloud_drives to connect my Baidu Netdisk and build a README index for it.
```

### orca-agent-triage

Two parts, written in Chinese. Triage: use when an Orca-managed bot or agent goes silent or errors out — it layers the fault (dead Orca terminal session vs CLI config vs network/provider), pins the timeline from logs, then applies a proven fix per class (Clash TUN for geo-blocked connections, a renamed custom provider in `opencode.jsonc` for quota exhaustion, a `reasoning_effort` change for GLM HTTP 400 code 1210). Onboarding: the machine's agent roster, integration experiences for WorkBuddy/CodeBuddy, Qoder CLI and dsh-TUI, and why 小龙虾 (OpenClaw) and 豆包 cannot join directly plus their ready workarounds.

```text
Use $orca-agent-triage to find out why my opencode bot stopped answering.
```

## Install

### Option A: skills.sh after publishing

After pushing this repository to GitHub, install from the new repository:

```bash
npx skills@latest add <your-github-username>/skills
```

Select the skills you want when prompted.

### Option B: local symlink for Codex or Claude

From the repository root:

```bash
./scripts/link-skills.sh codex
```

For Claude Code:

```bash
./scripts/link-skills.sh claude
```

You can also pass a custom destination:

```bash
./scripts/link-skills.sh "$HOME/.my-agent/skills"
```

## Development Strategy

This repository follows a small, composable skill architecture:

- keep each skill in its own directory under `skills/`;
- keep `SKILL.md` concise and procedural;
- move detailed checklists into `references/`;
- keep scripts deterministic and runnable without loading large context;
- use plugin metadata and symlink scripts for local deployment;
- add one skill at a time, then validate it on real prompts before adding more.

## Release Checklist

1. Update `README.md` and `README.zh.md` if install or usage changes.
2. Run `./scripts/list-skills.sh`.
3. Validate each `SKILL.md` with your preferred skill validator.
4. Commit and push to GitHub.
5. Install via `npx skills@latest add <your-github-username>/skills`.

## License

MIT
