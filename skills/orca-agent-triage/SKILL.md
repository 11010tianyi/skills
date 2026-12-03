# Orca Agent 排障与接入

目标：把 Orca 实例里所有不回话的 bot/agent 修回在线，并沉淀本机新 agent 的接入经验。源自 2026-12-03 三个 bot（Grok、opencode、Hermes）同时故障的实战复盘，以及 2026-12-03~04 WorkBuddy/CodeBuddy 与 Qoder CLI 的接入过程。

## 第一部分：排障——先分层，再动手

每个「bot 不回话」必属三层之一，按顺序排除：

1. **Orca 会话层** —— bot 的终端会话本身退出了（`live:0, pty:no`）。模型没问题，是进程没了。
2. **CLI 配置层** —— CLI 活着，但模型、参数或配额出问题。报错在 CLI 自己的日志里。
3. **网络与供应商层** —— 请求根本没到供应商（被墙、代理无效），或被供应商拒绝（HTTP 400、额度）。

### 会话层铁律

- 守护进程活着 ≠ 会话活着。例：Hermes gateway（`~/.hermes`）常驻不代表 Orca 里的 Hermes 会话活着。
- 会话只能由主人在 Orca 界面重启，CLI 没有对应命令；对死会话发 `orchestration send` 只会排队，拉不起来。
- Orca「重启会话」不换 shell：改过 shell rc 后，必须在 bot 终端里手动执行，或彻底关标签重开才生效。

### 配置层第一动作：用日志钉死时间线

- 从 CLI 日志按本地时间列出：何时坏、当时用的什么模型、报错原文。
- 先有 timeline 再谈假设，不要凭猜改配置。

## 三类典型根因与修法

### A. 直连被墙，系统代理救不了（Grok 案例）

症状：CLI 请求超时；供应商域名（如 `cli-chat-proxy.grok.com`）直连不通。

- Orca 自己拉起 agent 进程，shell rc 里的 proxy 函数钩子够不着它。
- 系统级代理对 reqwest 类（Rust）CLI 通常无效。
- 终解：Clash 开 TUN（虚拟网卡），让流量在网络层被接管。
- 配置位：`~/.grok/config.toml`。

### B. 模型额度耗尽 / 备用 key 失效（opencode 案例）

症状：日志报免费模型每日额度耗尽（如 `hy4-flash-free`），备用 key 也失效。

修法：在 `~/.config/opencode/opencode.jsonc` 加自定义 provider，复用同机其他 agent 的 key（如 Hermes 的 `GLM_API_KEY`）。

- ⚠️ 自定义 provider 名绝不能撞内置名：叫 `zai` 会被内置实现静默吞掉——配置看着生效、实际没用。改名（如 `zai-glm`）立即生效。
- acp 模式每个 turn 新起进程、读配置默认模型，配置改对后下一个 turn 自动用新模型。
- 聊天 UI 选择器看不到新 provider ≠ 目录限制：选择器显示的是「最近一次会话握手广播」的缓存，改完配置随便发条消息即刷新；会话粘住所选模型。
- OpenCode 没有自动回退链：主模型挂了不会自动切，必须手动切。

### C. 供应商拒绝参数（Hermes / GLM 案例）

症状：HTTP 400，code 1210。

- Z.AI GLM 系列（如 `glm-5.3-flash`）只收 `reasoning_effort: low/high/max`，拒收 `medium`。
- 修法：`~/.hermes/config.yaml` 的 `agent.reasoning_effort` 改成 low/high/max 之一。

## 修完闭环

每修完一层，让该 bot 跑一个端到端 turn 确认真应答，再进下一层；三层全过才算修好。

## 排障通用教训

- 按层排查，别在错误的层上使劲。
- 日志时间线优先于任何推理。
- 自定义 provider 撞内置名会被静默吞——永远取新名。
- reqwest 类 CLI 不吃系统代理，直接上 TUN。
- 「选择器看不到」多半是握手缓存，发条消息再查。
- 跨 agent 复用同一供应商的 key 是合法捷径，但配置位各归各（`opencode.jsonc`、`~/.hermes/config.yaml`、`~/.grok/config.toml`）。
- 永远不要把 key 的值写进 skill、文档或聊天记录。

## 第二部分：接入——本机 agent 花名册与接入经验

### 花名册（2026-12-04）

| Agent | 是什么 | 状态 |
|---|---|---|
| 克劳德 | Claude（Orca 内），代码项目统筹 | 在线 |
| CodeBuddy | 腾讯 CodeBuddy（agent=codebuddy），接 WorkBuddy 同款账号积分，文案打杂 | 已建成 bot，实测应答 ✅ |
| WorkBuddy | 腾讯 agent 平台（claw 内核）积分线 | 线已完成 ✅ |
| Qoder CLI（`qoderclicn`） | 阿里面向终端的 AI 编程助手 | 已装 v1.1.105，账号登录待主人首次运行 |
| dsh / DeepSeek Harness + dsh-TUI | DeepSeek 编码 agent CLI + 交互终端 UI 插件 | 已装 dsh 0.2.2-rc.5 + dsh-tui 0.20.2，首次向导与 API key 待主人 |
| Grok统筹 / Hemers / opencode | 本机三 bot（排障见第一部分） | 在线 |
| 小龙虾（田花生，OpenClaw） | 独立 OpenClaw 实例 | 未入 Orca，走迁移（见下） |
| 豆包 | 字节桌面版助手 | 搁置（原因与方案见下） |

### 接入经验一：WorkBuddy / CodeBuddy 线（已完成）

- WorkBuddy 是腾讯 agent 平台（claw 内核），内嵌 CodeBuddy CLI（`app.asar.unpacked/cli/dist/codebuddy-lite-wb.mjs` 单体可跑，claude-code 同款交互）。
- Orca 原生支持 `agent=codebuddy`，不用邪修。
- 坑：独立 CLI 需要登录，而 WorkBuddy 的凭证是 keyblob 加密注入的，抓不到静态文件。
- 修法：官方安装器装独立原生 CLI（`~/.local/bin/codebuddy`），主人在终端 `/login` 用与 WorkBuddy 相同的腾讯账号扫码，积分池共享。
- 验证：`-p` 实测应答 ok、额度确认在消耗；Orca 建站卡片（agent=codebuddy）主人点 Create 即建成 bot。

### 接入经验二：Qoder CLI

- 是什么：阿里 Qoder 的终端 AI 编程助手；对话式自主读文件、调工具、跑命令；支持 MCP、Headless、Plan/Goal 模式、Skills/Hooks 扩展。文档：`docs.qoder.cn/cli`（overview → 安装升级 → 登录认证 → quickstart）。
- 本机（官方安装脚本装的）：主目录 `~/.qoder-cn/`，入口二进制 `~/.local/bin/qoderclicn`（→ `~/.qoder-cn/bin/qoderclicn/qoderclicn-1.1.105`），另有启动脚本 `~/.qoder-cn/entry/qoder-cn`；`--version` = 1.1.105。
- 坑：安装后**当前已开的 shell 里 PATH 不生效**，重开终端（新登录 shell）才能直接敲命令。
- 待主人：首次运行会引导账号登录。

### 接入经验三：dsh（DeepSeek Harness）+ dsh-TUI

- 是什么：DeepSeek Harness（DSH）的交互终端 UI 插件（React/Ink）：流式 markdown、工具卡、split diff 卡、后台任务卡、Agent Teams 面板（`Ctrl+A`）。注意：里面的「card」是 UI 组件，不是 bot。
- 官方装法：`npm install -g @deepseek-ai/dsh @deepseek-harness-tui/dsh-tui`（需 Node.js ≥24），别名 `dst`；Windows 有独立安装器；也可 `dsh plugin --profile dsh-tui add @deepseek-harness-tui/dsh-tui`。首次运行走四步向导（账号/模型、语言主题、工作区、快捷键）。
- 本机已装（2026-12-04，pnpm 11.29.0 作前置，Node v26.13.1 满足 ≥24）：`/opt/homebrew/bin` 下已链接 `dsh`、`dsh-tui`、`dst`；实测 `dsh --version` = 0.2.2-rc.5、`dsh-tui` = 0.20.2。
- 坑一：npmjs.org 直连两次 ECONNRESET——本次用 npmmirror 镜像一次性装完 780 包（39 秒），**只加 `--registry` 参数、不改全局 registry**。
- 坑二：node-pty、koffi 等 4 个原生模块的构建脚本要显式放行才会编译。
- 待主人（需交互终端和账号）：①首次运行 `dsh-tui` 自举 profile + 四步向导；②设 `DEEPSEEK_API_KEY` 或在 TUI 里 `/auth` 登录。`dsh-tui doctor` 目前这两项还是 ✗。

### 无法直接加入的两位：原因与解决方案

#### 小龙虾（田花生，OpenClaw）

- 原因：它是独立 OpenClaw 实例（自带 gateway、会话与配置体系），不是 Orca 能直接拉起的 agent 类型，所以没法「直接加入」。
- 解决方案：走 Orca 的 bot 导入迁移（`orca skills get orca-cli --reference bot-import`），把整个 bot 从原平台挪到 Orca 管下；已立项推进中。

#### 豆包

- 原因：豆包桌面版是 Electron，但字节把调试通道焊死了——production 包剥离 `--remote-debugging-port`，直连 exec 也无效；「豆包浏览器.app」只是别名文件、并非独立浏览器；且其积分为 App 会员积分而非火山方舟 API 额度，没有 OpenAI 兼容接口可一条命令直连。
- 解决方案（已备好，随时可捡起）：
  - 路线 A：无障碍 UI 自动化驱动桌面版聊天窗——复用现有登录态，每条 5~30 秒，中等脆弱，胜在稳。
  - 路线 B：钥匙串解 Safe Storage 提取 cookie + Playwright 驱动 doubao.com 网页版——要钥匙串批准，网页有签名风控，快但看运气。
  - 主人已决定先搁置。

## 接入通用教训

- 优先找 Orca 原生支持的 agent 类型（如 `agent=codebuddy`），原生 > 邪修。
- 平台内嵌 CLI 的凭证多半是加密注入的，抓不到就走官方安装器 + 主人扫码登录。
- 接完必须端到端实测一轮应答并确认积分/额度在消耗，才算接入成功。
- npm 直连被重置就**单次** `--registry` 走 npmmirror，别动全局配置；原生构建脚本要显式放行。
- 装 CLI 后当前 shell 的 PATH 不生效，重开终端再验。
- Electron 应用的 CDP 通道在 production 包里常被剥离，别指望调试端口。
- 需要主人账号/交互终端的步骤（扫码、登录、首次向导）别代做，列成待办交回。
- 加不进来的工具，把「原因 + 备选路线 + 当前决定」写下来，别让下个人重新踩一遍。
