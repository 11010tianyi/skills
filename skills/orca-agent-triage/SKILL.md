# Orca Agent Triage

Goal: bring every silent or erroring Orca bot/agent back online. Distilled
from a 2026-12-03 session where three bots (Grok, opencode, Hermes) failed at
once for three different reasons.

## Layer the fault before touching anything

Every "bot stopped answering" belongs to exactly one of three layers. Rule
them out in order.

1. **Orca session layer** — the bot's terminal session itself exited
   (`live:0, pty:no`). Nothing about the model is wrong; the process is gone.
2. **CLI config layer** — the CLI runs but the model, a parameter, or a quota
   is broken. Errors show up in the CLI's own logs.
3. **Network / provider layer** — the request never reaches the provider
   (geo-block, useless proxy) or the provider rejects it (HTTP 400, quota).

### Session-layer iron rules

- A living daemon does not mean a living session. Example: the Hermes gateway
  (`~/.hermes`) can run fine while the Hermes session inside Orca is dead.
- Only the owner can restart a session, from the Orca UI. No CLI command
  exists. Sending `orchestration send` to a dead session only queues the
  message; it does not revive anything.
- Orca's "restart session" does not swap the shell. After editing a shell rc,
  either run it by hand inside the bot terminal or close and reopen the tab
  completely.

### Config-layer first move: pin the timeline from logs

- From the CLI log, list by local time: when it broke, which model was in
  use, and the exact error text.
- Build the timeline before forming any hypothesis. Do not edit config on a
  guess.

## Three proven root causes and their fixes

### A. Direct connection geo-blocked, system proxy useless (Grok case)

Symptom: CLI requests time out; the provider domain (for example
`cli-chat-proxy.grok.com`) is unreachable on a direct connection.

- Orca spawns the agent process itself, so proxy functions hooked in shell rc
  never run for it.
- System-level proxies usually do not apply to reqwest-based (Rust) CLIs.
- Working fix: enable Clash TUN (virtual NIC) so traffic is captured at the
  network layer.
- Config lives at `~/.grok/config.toml`.

### B. Model quota exhausted / backup key dead (opencode case)

Symptom: logs show the free model's daily quota exhausted (for example
`hy4-flash-free`), and the backup API key is also invalid.

Fix: add a custom provider in `~/.config/opencode/opencode.jsonc` that
reuses another agent's key on the same machine (for example Hermes'
`GLM_API_KEY`).

- Never name the custom provider after a built-in one: a provider called
  `zai` is silently swallowed by the built-in implementation — the config
  looks applied but does nothing. Rename it (for example `zai-glm`) and it
  works.
- In acp mode each turn spawns a fresh process that reads the configured
  default model, so once the config is right the next turn uses it.
- The chat UI model selector not showing the new provider is a cache, not a
  directory restriction: the selector reflects the last session handshake
  broadcast. Send any message after editing the config and it refreshes.
  The session then sticks to the model you picked.
- OpenCode has no automatic fallback chain: a dead primary model never
  switches on its own; switch manually.

### C. Provider rejects a parameter (Hermes / GLM case)

Symptom: HTTP 400, code 1210.

- Z.AI GLM models (for example `glm-5.3-flash`) only accept
  `reasoning_effort` of `low`, `high`, or `max`; they reject `medium`.
- Fix: set `agent.reasoning_effort` in `~/.hermes/config.yaml` to one of the
  accepted values.

## Close the loop

After fixing each layer, run one end-to-end turn with that bot and confirm a
real answer before moving to the next layer. All three layers passing is
"fixed".

## General lessons

- Triage by layer; never push on the wrong one.
- Log timelines beat reasoning from memory.
- Custom providers must never collide with built-in names — always rename.
- reqwest-based CLIs ignore system proxies; go straight to TUN.
- "Selector does not show it" often means a stale handshake cache, not a
  missing capability — send one message and recheck.
- Reusing one provider's key across agents is a legitimate shortcut, but
  each agent keeps its own config location (`opencode.jsonc`,
  `~/.hermes/config.yaml`, `~/.grok/config.toml`).
- Never write a key's value into a skill, a doc, or a chat message.

## Reference final states (2026-12-03)

| Agent | Root cause | Final fix | Config location |
|---|---|---|---|
| Grok | direct connection geo-blocked | Clash TUN | `~/.grok/config.toml` |
| opencode | quota exhausted + backup key dead | custom provider `zai-glm` reusing `GLM_API_KEY` | `~/.config/opencode/opencode.jsonc` |
| Hermes | GLM rejects `reasoning_effort: medium` | set low/high/max | `~/.hermes/config.yaml` |

Dead sessions are always restarted from the Orca UI.
