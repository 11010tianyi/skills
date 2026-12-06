# Orca Agent 排障与接入

目标：把 Orca 实例里所有不回话的 bot/agent 修回在线，并沉淀新 agent 的接入经验。源自 2026-12-03 三个 bot（Grok、opencode、Hermes）同时故障的实战复盘，以及 2026-12-03~07 WorkBuddy/CodeBuddy、Qoder CLI、DeepSeek dsh 与字节 Trae CLI 2.0 的接入结项过程。

## 第一部分：排障——先分层，再动手

每个「bot 不回话」必属三层之一，按顺序排除：

1. **Orca 会话层** —— bot 的终端会话本身退出了（`live:0, pty:no`）。模型没问题，是进程没了。
2. **CLI 配置层** —— CLI 活着，但模型、参数或配额出问题。报错在 CLI 自己的日志里。
3. **网络与供应商层** —— 请求根本没到供应商（被墙、代理无效），或被供应商拒绝（HTTP 400、额度）。

### 会话层铁律

- 守护进程活着 ≠ 会话活着。例：Hermes gateway（`~/.hermes`）常驻不代表 Orca 里的 Hermes 会话活着。
- 会话只能在 Orca 界面里手动重启，CLI 没有对应命令；对死会话发 `orchestration send` 只会排队，拉不起来。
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

## 第二部分：接入——CLI agent 接入经验

四个已结项的接入案例（原生通道：CodeBuddy、DeepSeek dsh；借道 ACP：Qoder CLI、字节 Trae CLI 2.0）+ 一个待迁移案例（OpenClaw），均为可复用的通用做法。

### 腾讯 WorkBuddy / CodeBuddy（claw 内核平台抽独立 CLI）

- WorkBuddy 是腾讯 agent 平台（claw 内核），内嵌 CodeBuddy CLI（`app.asar.unpacked/cli/dist/codebuddy-lite-wb.mjs` 单体可跑，claude-code 同款交互）。
- Orca 原生支持 `agent=codebuddy`，不用邪修。
- 坑：独立 CLI 需要登录，而平台内嵌版的凭证是 keyblob 加密注入的，抓不到静态文件。
- 修法：官方安装器装独立原生 CLI（`~/.local/bin/codebuddy`），在终端 `/login` 用与平台相同的腾讯账号扫码，积分池共享。
- 验证：`-p` 实测应答 ok、额度确认在消耗；Orca 建站卡片（agent=codebuddy）确认后即建成 bot。

### 阿里 Qoder CLI

- 是什么：终端 AI 编程助手；对话式自主读文件、调工具、跑命令；支持 MCP、Headless、Plan/Goal 模式、Skills/Hooks 扩展。文档：`docs.qoder.cn/cli`（overview → 安装升级 → 登录认证 → quickstart）。
- 安装（官方脚本）：主目录 `~/.qoder-cn/`，入口命令 `qoderclicn`（软链到版本化二进制），另有启动脚本 `~/.qoder-cn/entry/qoder-cn`。
- 坑：安装后**当前已开的 shell 里 PATH 不生效**，重开终端（新登录 shell）才能直接敲命令。
- 收尾：首次运行会引导账号登录，需交互终端。
- 已验证的接入姿势：经 cline 宿主垫片接入编排（垫片见「借道已知 agent 类型」篇），含编排 reply 命令应答，端到端验收通过。

### 借道已知 agent 类型：版本闸 + ACP 桥垫片（goose/cline 宿主模式）

- 动机：目标 CLI 不在宿主平台的 agent 清单里，但清单里有协议相近的「宿主」类型（如 goose、cline）——可以写垫片让宿主类型驱动真 CLI。
- 先逆向再动手：宿主的 agent 清单与适配器定义都打包在平台 App 的 `app.asar` 里。asar 格式简单（双 pickle 头，JSON 索引在偏移 16 处），手写 Python 解包器即可抽取；grep 适配器定义（`agent:`<id>``）拿 command / args / env / minimumVersions / 协议期望，比逐项试错省一个数量级的 token。
- 两道闸：① **版本闸**——平台先跑 `宿主 --version` 探测，低于 `minimumVersions` 直接拒绝建站/对话；② **协议闸**——各宿主的协议入口不同（goose 是 `acp` 子命令，cline 是 `--acp` 标志加专属 env 变量），TUI 型 CLI 不自带这些协议模式，需要 ACP 桥。
- ACP 桥最小实现：stdio 上的 JSON-RPC（initialize 握手、session/new、session/load、session/prompt），prompt 转调真 CLI 的无界面模式（`-p`），输出以 `session/update` 通知流回，结束回 `stopReason: end_turn`。
- 平台对 goose 有个可利用的细节：set_config_option 的确认逻辑会对「权限模式未被确认」抛错中止聊天，因此 session/new/load 响应里要声明与权限模式一致的 configOptions。
- 垫片按 `argv[0]` 自适应多 profile：名为 goose → 伪装版本 + 转调 A 后端；名为 cline → 伪装另一个版本 + 转调 B 后端；一份代码两个入口。

### 编排问询的应答机制（借道 bot 必读）

- 编排方给 bot 发问询后，**纯聊天文本不算应答**——bot 必须在 turn 里实际执行编排平台的回复命令（如 `orchestration reply --id <msgId> --body <文本>`），平台按命令注册应答。
- 无界面（`-p`）型 CLI 默认的权限策略会自动拒绝一切命令执行——必须带权限跳过参数（与平台对自家 agent 的做法一致），否则回复命令被拒，编排方收到「turn 结束但无应答」。
- CLI 会话历史里存有「命令被拦截」的旧账时，模型会只讨论不执行——需要明示「权限已解锁，请实际执行」。
- 验收方法：给 bot 发带唯一标记的问询，收到按 requestId 对上号的正式应答邮件才算通。

### DeepSeek dsh + dsh-TUI

- 是什么：DeepSeek Harness（DSH）的交互终端 UI 插件（React/Ink）：流式 markdown、工具卡、split diff 卡、后台任务卡、Agent Teams 面板（`Ctrl+A`）。注意：里面的「card」是 UI 组件，不是 bot。
- 官方装法：`npm install -g @deepseek-ai/dsh @deepseek-harness-tui/dsh-tui`（需 Node.js ≥24），别名 `dst`；Windows 有独立安装器；也可 `dsh plugin --profile dsh-tui add @deepseek-harness-tui/dsh-tui`。首次运行走四步向导（账号/模型、语言主题、工作区、快捷键）。
- 实测记录（2026-12-04）：pnpm 作前置；npm -g 装完在 homebrew Node 下链进 `/opt/homebrew/bin`（`dsh`、`dsh-tui`、`dst`）；实测版本 dsh 0.2.2-rc.5、dsh-tui 0.20.2。
- 坑一：npmjs.org 直连两次 ECONNRESET——用 npmmirror 镜像一次性装完 780 包（39 秒），**只加 `--registry` 参数、不改全局 registry**。
- 坑二：node-pty、koffi 等原生模块的构建脚本要显式放行才会编译。
- **核心经验：能不能打开会话，不看包装没装上，而看 profile 的 `bundles` 里有没有挂上 `@deepseek-harness-tui/dsh-tui`。**
- 首次运行会自动执行 `dsh plugin --profile dsh-tui add ...`，用 pnpm 初始化 `~/.dsh/profiles/dsh-tui/`。这一步常常没有进度条，网络慢时看起来像卡死；中断后再进 TUI，很容易变成半成品——依赖已经写进 `package.json`，但组合层没写完。
- `dsh-tui doctor` 的盲区：它只检查 Node / dsh / pnpm 版本、profile 目录和启动器是否对齐、API key 在不在，**不检查组合结果里有没有 `id: dsh-tui` 这一行**。所以会出现「doctor 全绿，会话却报 the dsh-tui profile has no dsh-tui row」。
- 真正的清单在 `~/.dsh/profiles/dsh-tui/package.json`，正常应是依赖和 bundles 同时包含这个包：

  ```json
  "dependencies": {
    "@deepseek-harness-tui/dsh-tui": "0.20.2"
  },
  "dsh": {
    "profile": {
      "bundles": [
        "@deepseek-ai/dsh-base",
        "@deepseek-harness-tui/dsh-tui"
      ]
    }
  }
  ```

- 典型坏相：包装在了 `dependencies` 里，`bundles` 却只有 `@deepseek-ai/dsh-base`。会话组合只认 `bundles`，所以 `--dump-config` 里找不到 `id: dsh-tui`。用户层的 `cordis.patch.yml` 是空 `[]` 属正常，不用往那里补行。
- 再跑一遍 `dsh plugin add` 不一定能修好：包已经在时 pnpm 会报 `Already up to date` 并很快结束；只有它能从 profile 的 `node_modules` 解析到该包、并且读到 `dsh.bundle.patch` 时，才会把名字追加进 `bundles`；解析失败时它会静默当成普通依赖，不报明显错误——这就是「add 成功了，bundles 还是只有 dsh-base」的原因。
- 不要用 `/kernel` 换内核来「修」，那只是切到 Claude/Codex 后端，补不上缺的这一行。
- 修法：确认 `node_modules/@deepseek-harness-tui/dsh-tui/package.json` 和同目录的 `cordis.patch.yml` 都在，然后直接把 `@deepseek-harness-tui/dsh-tui` 追加到 `bundles`（放在 `dsh-base` 后面），再用两行验收：

  ```bash
  dsh --profile dsh-tui --dump-config 2>&1 | rg "id: dsh-tui"
  dsh-tui
  ```

  能搜到 `id: dsh-tui`，且不再出现 has no dsh-tui row，组合就修好了。
- 密钥是另一件事：会话能打开之后，仍要在引导里登录 DeepSeek，或设置 `DEEPSEEK_API_KEY`，否则仍可能停在 “DSH is still starting”。
- 版本白名单坑（2026-12-05）：dsh-tui 0.20.2 的适配器只校验引擎 ∈ {0.2.0-rc.2, 0.2.1-rc.2~rc.5}，而 `dsh-tui update` 报「已成套最新」的引擎却是 0.2.2-rc.5——上游打包错位，报错为 `ADAPTER_UNAVAILABLE`。修法：`npm install -g @deepseek-ai/dsh@0.2.1-rc.5` 降到白名单内的版本（原生构建脚本要显式放行）。
- 认证类型坑：平台账号登录拿到的 OAuth token ≠ `DEEPSEEK_API_KEY`（sk- 型 API key，需在 platform.deepseek.com 的 API keys 页创建）；dsh-tui 的 doctor 只查环境变量与凭据库里有没这个变量，不查 OAuth grant。
- 无头模式不稳定坑：`dsh-tui run` 同一条命令间歇性成功/挂起 30 分钟零输出——复刻精确 spawn 配方（同 argv/cwd/env/stdin/进程组）逐项排除后定性为上游运行时问题，与调用方无关。对策：调用方对「零输出 + 非零退出」自动重试一次；若仍不稳，果断止损（交互 TUI 在终端里是正常的，可以先用起来）。
- 环境注入坑：平台以受监管进程拉起垫片时，垫片继承的环境是精简的（PATH 缺 homebrew/node，后端找不到 node 解释器直接 127）。修法是仅在 `PATH` 前补齐工具目录，同时**完整保留宿主传入的 `ORCA_*` 运行时变量**；若整包替换成旧会话 dump 出的环境快照，会把失效的 `ORCA_AGENT_SESSION_ID` / `ORCA_BOT_TOOLS_TOKEN` 带进去，反而干扰编排命令。
- 垫片生命周期坑：协议 shim 进程长寿、跨 turn 复用——改了垫片代码必须杀旧进程（或等下一个新进程），否则新逻辑永远不生效，表现为「补丁没用了」。
- **原生接入结项（2026-12-06~07）**：新版 Orca 已原生支持 `agent=dsh`（直连 `dsh --profile acp`），不再需要 `goose` 垫片 + `dsh-tui run`。
  - **默认通道坑**：`@deepseek-ai/dsh-acp-app` 内置 `id: acp` 把默认 provider 写死为 `deepseek-official`（API Key 通道），导致用 `dsh web` 登录 DeepSeek 账号后新建会话仍报 `no API key for provider route "deepseek-official"`。
  - **修法（双通道共存 + 命名区分）**：
    1. 在 `~/.dsh/profiles/acp/cordis.patch.yml` 覆盖 `id: acp` 为 `deepseek-account` 并指定默认模型，同时用 `llm-deepseek-account` 的 `modelOverrides` 给账号组加后缀区分（保留动态 `/models` 拉取，避免与 API Key 组同名无法辨认）：

       ```yaml
       - id: acp
         config:
           provider: deepseek-account
           model: deepseek-v4-pro
       - id: llm-deepseek-account
         config:
           modelOverrides:
             deepseek-v4-pro:
               name: "DeepSeek-V4-Pro (账号)"
             deepseek-flash:
               name: "DeepSeek-V4.1-Flash (账号)"
       ```

    2. 在 `~/.dsh/.credentials.yaml`（严格 `0600` 权限，或在 `dsh web` 的 Models 页面保存）写入 `version: 1` / `refs.DEEPSEEK_API_KEY` 后，下拉列表同时展示「账号额度组 + API Key 组」共 4 个模型互为备胎，且 `dsh-tui doctor` 全绿。
  - **缺包 warning**：在降级后的 `dsh 0.2.1-rc.5` 上，Orca 注入的 `orca-agent-hooks (@deepseek-ai/dsh-hooks-claude-code)` 会报 `ERR_MODULE_NOT_FOUND` warning，不影响登录与 ACP 对话。

### 字节 Trae CLI 2.0（豆包体系 CLI · 已结项，借道 `kiro` 透明直通原生 ACP）

- 是什么：字节官方终端 AI 编程工具（`traecli 0.219.0`，软链至 `traex`），内置豆包 Seed（`Doubao-Seed-Code` / `Doubao-Seed-2.1-Pro` / `Turbo`）、DeepSeek、Qwen、GLM、Kimi 等多模型，且**自带完整原生 ACP 服务端**（`traecli acp serve --yolo`），支持流式输出、工具调用、图片输入、MCP 与会话恢复。
- **为什么选 `kiro`（`kiro-cli`）当壳**：对比 Orca 内置适配器后，`kiro` 是零冲突、零协议摩擦的最优壳——本机无 `kiro-cli` 占用；Orca 默认扫 `~/.local/bin/kiro-cli`；**没有** `goose`/`kimi` 的强制 `permissionModeConfig` 门控；**没有** `cline`/`aug` 的 `botToolsOff` 或 `dropsPromptImages` 限制；也没有 `kilo`/`mimo-code`/`opencode2` 的 OpenCode 方言模式分叉。
- **透明直通垫片（无需手写 JSON-RPC 代理）**：将薄 Python 垫片链至 `~/.local/bin/kiro-cli`，只做三件事：
  1. `--version` 返回 `kiro-cli 3.1.0`（满足 `minimumVersions: ["3.1.0"]`）；
  2. `chat --list-models --format json` 转调 `traecli --enable personal_user_login models --json`，以 `config_name || name` 作为 `model_id` 输出 Kiro 模型列表 JSON；
  3. 收到 `acp ...` 时补齐 `PATH`（保留全部宿主 `ORCA_*` 变量）并直接 `os.execve` 转交 `traecli --enable personal_user_login acp serve --yolo`——由 `traecli` 原生进程直连 Orca，零中间代理开销与僵尸进程问题。
- **个人账号登录核心坑（2026-12-07）**：`traecli 0.219.0` 默认将 `personal_user_login` 特性开关设为关闭（`under development: false`），直接执行 `traecli login` 会强制走企业版 ToB SSO（拒收个人豆包账号、飞书提示购买企业版）。
  - 解法：显式启用特性开关完成个人授权：

    ```bash
    traecli --enable personal_user_login login --personal
    # 若本机 TRAE 桌面客户端已登录个人账号，也可尝试：
    traecli login --from-app
    ```

  - 登录成功后，垫片拉起 `acp serve` 与 `models --json` 时均需带 `--enable personal_user_login`。
- 验收：建站 `agent=kiro`，`orca bot list` 可见，`kiro-cli chat --list-models --format json` 返回完整模型清单，编排问询收到正式 `orchestration reply` 回执即结项。

### 遗留未直接接入项：现状与解决方案

#### OpenClaw（小龙虾）——当前唯一遗留项

- 原因：独立 OpenClaw 实例自带 gateway、会话与配置体系，不是 Orca 能直接拉起的 agent 类型，没法「直接加入」。
- 解决方案：走 Orca 的 bot 导入迁移（`orca skills get orca-cli --reference bot-import`），把整个 bot 从原平台挪到 Orca 管下。

#### 豆包桌面版（已由 Trae CLI 2.0 替代结项）

- 桌面版现状：豆包桌面版是 Electron，production 包剥离 `--remote-debugging-port`，直连 exec 也无效；「豆包浏览器.app」只是别名文件、并非独立浏览器；其积分为 App 会员积分而非火山方舟 API 额度，没有 OpenAI 兼容接口可一条命令直连。
- 当前决定：**豆包/字节体系的编程 CLI 接入已由上文 Trae CLI 2.0（借道 `kiro` 原生 ACP + 个人账号登录）结项**；若将来仍需驱动豆包桌面端/网页端会员额度，可按需启用备选路线（A：无障碍 UI 自动化驱动桌面聊天窗；B：提取 cookie + Playwright 驱动 doubao.com 网页版）。

## 接入通用教训

- 优先找 Orca 原生支持的 agent 类型（如 `agent=codebuddy`、`agent=dsh`），原生 > 邪修。
- 目标 CLI 自身已带原生 ACP 服务端时（如 `dsh --profile acp`、`traecli acp serve`），优先用薄垫片 `os.execve` 透明直通，不要自己重写 JSON-RPC 代理或反复起无头一次性子进程。
- 选借壳宿主前先查平台适配器源码，优先挑未占用、无 `permissionModeConfig` 强校验、无 `botToolsOff`/`dropsPromptImages` 限制的壳（如 `kiro`）。
- 垫片补齐精简 `PATH` 时，只前置缺失的工具目录、完整保留宿主传入的 `ORCA_*` 运行时变量；切忌把旧会话全量环境快照整包覆写进去，否则会污染编排令牌。
- 遇到 CLI 默认强制企业版登录时，先查 `features list` 与 `login --help` 确认是否存在未默认开启的个人登录特性开关（如 `personal_user_login`）。
- 「装好了」和「组合好了」是两件事：验收要打到组合层的产物（如 profile 的 `bundles`/`--dump-config`），别只信 doctor 这类环境检查。
- 平台内嵌 CLI 的凭证多半是加密注入的，抓不到就走官方安装器 + 扫码登录。
- 接完必须端到端实测一轮应答并确认积分/额度在消耗，才算接入成功。
- 编排问询的应答靠 bot 实际执行回复命令，不是聊天文本——权限参数和会话旧账都要照顾到（见「编排问询的应答机制」）。
- 协议垫片进程长寿跨 turn：改垫片代码必须杀旧进程，否则新逻辑永远不生效。
- 无头后端间歇性失败（同命令时好时坏）给调用方加一次自动重试，能救回大半；仍不稳就止损，别无限烧调用方预算。
- 配置文件里的自定义 provider/模型名不能与平台内置名撞（撞名会被静默吞掉），改名解决。
- npm 直连被重置就**单次** `--registry` 走 npmmirror，别动全局配置；原生构建脚本要显式放行。
- 装 CLI 后当前 shell 的 PATH 不生效，重开终端再验。
- Electron 应用的 CDP 通道在 production 包里常被剥离，别指望调试端口。
- 需要账号/交互终端的步骤（扫码、登录、首次向导）别代做，标成待办留给有账号的人。
- 叠加上游问题时设预算上限止损：修得动就修，修不动就保留垫片资产、写清现状与重开条件，别无限烧预算。
- 加不进来的工具，把「原因 + 备选路线 + 当前决定」写下来，别让下个人重新踩一遍。
