# Per-tool cost levers

Same four ideas everywhere — route to a cheap model, keep always-on context small, keep
sessions short, suppress verbose output. What differs is the knob and the billing model.

---

## GitHub Copilot

**Billing:** AI Credits since 2026-06-01, consumed by token usage — input, output, **and
cached** — at each model's API rate. Completions and Next Edit are free.

| Lever | How |
|---|---|
| Model per task | `model:` in each `.github/agents/*.agent.md` |
| Auto routing | `"github.copilot.chat.agent.model": "auto"` — picks cheaper per task, discount on eligible plans |
| Loop cap | `"chat.agent.maxRequests": 10` |
| Avoid 13× | Copilot code review carries a 13× multiplier — use the local `review` agent for routine PRs |
| Measure | Context window control in chat input → session credits |

---

## Claude Code

**Billing:** subscription (Pro/Max) or API tokens. Prompt caching is automatic; cache reads
are heavily discounted, so a *stable* prefix is what saves money.

| Lever | How |
|---|---|
| Model per task | `model:` in each `.claude/agents/*.md`; `"model": "sonnet"` default in `.claude/settings.json` |
| **`/clear` between tasks** | Bigger win than `/compact`. A new task on old context re-bills the whole history every turn |
| `/compact` at ~60% | Not 90% — compacting early gives a better summary because there's headroom to keep what matters |
| Subagents | Their context is discarded on return, so exploration never enters the main thread's billed history |
| CLAUDE.md 300–500 words | Kills 500–2,000 tokens of re-explanation per session, but it's re-sent every turn |
| Pre-approve read-only Bash | Each permission prompt is an extra round trip over full context |
| Measure | `/cost` |

---

## Cursor

**Billing:** token-based, with Auto model routing.

| Lever | How |
|---|---|
| `alwaysApply: true` budget | Those rules load on **every** request. Keep under 200 words total — `.cursor/rules/00-core.mdc` is 110 |
| Glob-scoped rules | `alwaysApply: false` + `globs:` loads only when matching files are in context. These can run to ~500 lines cheaply — put the detail here |
| Description-only rules | No globs, no alwaysApply → loaded only when the agent decides it's relevant. Cheapest tier |
| Max Mode | Sends far more context. Leave it off; turn on deliberately for one hard task, then off |
| Auto model | Default unless you have a reason to override |

The `alwaysApply` / `globs` / `description` split *is* Cursor's cost model. Anything you
put in the always tier is a tax on every message you will ever send in that repo.

---

## ChatGPT / Codex

**Billing:** tokens, and **reasoning tokens bill as output tokens** — which makes reasoning
effort the dominant lever, not prompt length.

| Lever | How |
|---|---|
| `model_reasoning_effort` | `minimal\|low\|medium\|high\|xhigh` in `~/.codex/config.toml`. Default to `medium`; `xhigh` only when genuinely stuck |
| Per-agent override | `model` / `model_reasoning_effort` in a custom agent file takes precedence over config.toml |
| Cheap subagents | `[agents]` defaults — bulk exploration doesn't need a frontier model |
| Repo guidance | `AGENTS.md` at repo root, read automatically. No repo-level config file exists |

---

## Gemini

**Billing:** tokens, with context caching at **10% of base input price**. Thinking tokens
are billed and are the line item people miss.

| Lever | How |
|---|---|
| **Auth mode gotcha** | Caching works with **API key** auth (Gemini API or Vertex). OAuth / Code Assist **cannot create cached content** — same prompts, full price |
| Stable prefix | Caching keys on an unchanging prefix. Put fixed context first, variable content last, or you get zero hits |
| Flash vs Pro | Route by task; Flash for pattern work |
| Repo guidance | `GEMINI.md` (symlinked to `AGENTS.md` here) |
| Measure | `/stats` — shows token usage and cached-token savings |

---

## The cross-tool trap: double-loading

`AGENTS.md` is read by Codex, Cursor, and Gemini CLI. Copilot and Claude Code have their
own files. If you end up with the same rules in `AGENTS.md` **and** in
`.github/copilot-instructions.md`, and your Copilot is configured to read both, you pay for
both copies on every request.

This kit avoids that: `AGENTS.md` is the source, `CLAUDE.md` imports it with `@AGENTS.md`,
`GEMINI.md` is a symlink to it, Cursor reads it natively and keeps only glob-scoped extras
in `.cursor/rules/`. Copilot's file is the one real duplicate, because Copilot needs its own
path — if your VS Code is set to read `AGENTS.md`, delete `.github/copilot-instructions.md`
rather than keeping both.

## The one lever that is the same everywhere

Cached input is cheap; changing input is not. Every one of these tools caches on a stable
prefix. So a long-but-unchanging instructions file can cost less than a short one you edit
daily, and reordering a prompt to put fixed context first is free money. Corollary: don't
tune your instructions file mid-session.
