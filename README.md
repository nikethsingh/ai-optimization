# ai-optimization

Token-cost controls for **GitHub Copilot, Claude Code, Cursor, Codex, and Gemini** — one
shared rules file plus thin per-tool adapters. Per-tool knobs and billing models are in
**`TOOLS.md`**; the verification harness is in **`measure/`**.

Built for token-based billing, which is now every one of these tools. For Copilot
specifically that's the AI Credits model that replaced premium requests on 2026-06-01:
credits are consumed by **input, output, and cached** tokens at each model's API rate.
Code completions and Next Edit stay free.

## Why this shape

Under Copilot's old per-request billing, prompt length was free and only turn *count*
mattered. Under token billing — all five tools — that inverts:

- Every turn re-sends the whole accumulated conversation, so **session length is
  superlinear in cost**. Long agent runs are the expensive thing, not many short ones.
- Always-on context (instructions files, MCP tool schemas) is billed on **every single
  request**. A 400-line instructions file is a tax on all traffic.
- Verbose agent output is billed twice: once as output, then again as input on every
  subsequent turn of that session.

So the levers are: route to cheap models, keep always-on context small, keep sessions
short and scoped, and suppress verbose output.

## Install

Copy `.github/` and `.vscode/` into your repo root. Fill in the Stack section at the bottom
of `.github/copilot-instructions.md` — that's the only required edit. Then check the
`model:` line in each `.github/agents/*.agent.md` against your model picker; the names here
are placeholders and the roster changes.

`measure/` is not Copilot config — it's tooling you run yourself. Put it anywhere, or keep
it out of the repo entirely.

### Where each file has to live

Each tool reads only from its own paths. Everything else is your choice.

```
your-repo/
├── AGENTS.md                    SOURCE OF TRUTH — Codex, Cursor, Gemini CLI read natively
├── CLAUDE.md                    one line: @AGENTS.md  (+ Claude-only notes)
├── GEMINI.md -> AGENTS.md       symlink
├── .github/
│   ├── copilot-instructions.md   always loaded, every request
│   ├── instructions/*.md         loaded when applyTo glob matches
│   ├── agents/*.agent.md         loaded only when you select the agent
│   ├── prompts/*.prompt.md       loaded only when you run the prompt
│   └── skills/<name>/SKILL.md    loaded only when judged relevant
├── .claude/
│   ├── agents/*.md               subagents, one model tier each
│   ├── skills/<name>/SKILL.md
│   └── settings.json             default model + pre-approved read-only commands
├── .cursor/rules/
│   ├── 00-core.mdc               alwaysApply: true  <- the expensive tier, 110 words
│   ├── frontend.mdc              globs: **/*.tsx    <- free until a .tsx is in context
│   └── tests.mdc                 globs
├── .vscode/settings.json         Copilot loop cap + Auto routing
├── codex-config.toml.example     install to ~/.codex/config.toml (global, not per-repo)
└── measure/                      yours; no tool reads it
```

Naming notes:

- Copilot's **custom chat modes were renamed to custom agents**: `.github/agents/*.agent.md`.
  Older VS Code wants `.github/chatmodes/*.chatmode.md`:
  ```bash
  mkdir -p .github/chatmodes
  for f in .github/agents/*.agent.md; do
    cp "$f" ".github/chatmodes/$(basename "$f" .agent.md).chatmode.md"
  done
  ```
- Skills read from `.github/skills/` (Copilot) and `.claude/skills/` (Claude Code);
  `.agents/skills/` also works for both. `~/.copilot/skills/` is personal and per-machine,
  so it can't be committed.
- Codex has **no repo-level config file** — repo guidance goes in `AGENTS.md`, and knobs
  like reasoning effort go in global `~/.codex/config.toml`.

### Why the loading rules matter for cost

Those right-hand annotations are the whole cost design, and it's the same shape in every
tool: exactly one always-on tier, kept short, plus lazy tiers where detail is free.

| tier | Copilot | Claude Code | Cursor | Codex / Gemini |
|---|---|---|---|---|
| always-on (expensive) | `copilot-instructions.md` | `CLAUDE.md` | `alwaysApply: true` | `AGENTS.md` |
| glob-scoped | `instructions/` + `applyTo` | — | `globs:` | — |
| on demand (free until used) | agents, prompts, skills | subagents, skills | description-only rules | custom agents |

Detail belongs in the bottom row. That's why the long guidance lives in
`skills/token-budget/SKILL.md` and the always-on files stay under 200 words.

## What's in it

| File                                       | Does                                                                                                         |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| `.github/copilot-instructions.md`        | Always-on rules. Scope control + context discipline. Deliberately short.                                     |
| `.github/instructions/*.instructions.md` | Path-scoped rules via`applyTo` globs, so frontend rules don't load for backend work.                       |
| `.github/agents/explain.agent.md`        | Read-only, cheapest model, no edit tools. Explanation should never touch a premium tier.                     |
| `.github/agents/bugfix.agent.md`         | Mid tier, hard stop at 2 failed attempts, narrowest test only.                                               |
| `.github/agents/ui.agent.md`             | Mid tier, reuse-first, frontend scope only.                                                                  |
| `.github/agents/review.agent.md`         | Local diff review. Copilot's own PR code review carries a 13x multiplier — reserve it for PRs that earn it. |
| `.github/prompts/*.prompt.md`            | Reusable task prompts that pre-specify location and scope, so the agent skips the exploration phase.         |
| `.github/skills/token-budget/SKILL.md`   | Lazy-loaded session hygiene. Loads only when relevant, unlike instructions files.                            |
| `.vscode/settings.json`                  | `maxRequests` cap, Auto routing, MCP auto-discovery off.                                                   |

The scope rules in `copilot-instructions.md` (no unrequested scope, no premature
abstraction, why-not-what comments, no compat shims) are the Karpathy-derived rules,
inlined rather than installed as a separate package — they're four rules, and a separate
always-on file would cost more than it saves.

## Ranked by actual impact

1. **Model tier per task.** Cheapest tier for explain/search, mid for implementation, top
   tier only when stuck. Biggest single lever; the agents enforce it.
2. **Session hygiene.** Fresh session per task. Never continue a long debugging session
   into an unrelated question.
3. **Budgets.** Set spending limits at enterprise, cost-center, and user level. This is the
   only lever that's a hard stop rather than a nudge.
4. **Suppressed output.** No full-file echoes, no full test-suite dumps, no narration.
5. **Small always-on context.** Short instructions file, MCP servers off when unused.
6. **Precise prompts.** Naming file and line up front removes the exploration phase.

## Anti-patterns this kit blocks

- Agent mode for "what does this function do" — agent mode carries tool-loop overhead that
  ask mode doesn't. `explain` mode has no edit or terminal tools at all.
- Full test suite runs on every iteration.
- The agent re-reading a file to confirm its own edit.
- Instructions files that grow to hundreds of lines and get billed forever.
- Copilot code review firing org-wide at a 13x multiplier.
- MCP servers left connected across all sessions, injecting schemas into every request.

## Maintenance

Monthly: re-check that `copilot-instructions.md` hasn't grown, disable unused MCP servers,
review whether high tiers are being used for simple tasks, and read the per-seat usage
breakdown to find the few users driving most spend. It's usually a default-model problem,
not a behavior problem.

## Proving it worked

Start at **`measure/README.md`** — a 30-minute, 3-step check: run 3 tasks with the kit off,
3 with it on, paste 6 numbers into `measure/quick.csv`, run `python3 measure/analyze.py`.

The rest of `measure/` is for when the number needs to survive scrutiny: `BENCHMARK.md`
(stricter 8-task protocol), `fetch-usage.sh` (team-wide credits from the GitHub API), and
`NORMALIZE.md` (why raw month-over-month totals prove nothing).

>>>>>>> b4555a5 (co-pilot optimization init)
>>>>>>>
>>>>>>
>>>>>
>>>>
>>>
>>
