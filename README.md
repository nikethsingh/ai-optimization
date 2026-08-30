# copilot-optimization

Cuts GitHub Copilot AI Credit burn. Built for the **usage-based billing** model that
replaced premium requests on 2026-06-01: credits are consumed by **token usage — input,
output, and cached**, at each model's published API rate. Code completions and Next Edit
suggestions stay free.

## Why this shape

Under the old per-request billing, prompt length was free and only turn *count* mattered.
Under token billing that inverts:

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

Copilot only reads these from exact paths. Everything else is your choice.

```
your-repo/
├── .github/
│   ├── copilot-instructions.md          always loaded, every request
│   ├── instructions/*.instructions.md    loaded when `applyTo` glob matches
│   ├── agents/*.agent.md                 loaded only when you select the agent
│   ├── prompts/*.prompt.md               loaded only when you run the prompt
│   └── skills/<name>/SKILL.md            loaded only when Copilot judges it relevant
├── .vscode/settings.json                 editor-side caps and routing
└── measure/                              yours; Copilot never reads it
```

Two naming notes:

- **Custom chat modes were renamed to custom agents**: `.github/agents/*.agent.md`. Older
  VS Code builds want `.github/agents/*.agent.md` instead. If your picker shows
  nothing, generate the legacy copies:
  ```bash
  mkdir -p .github/chatmodes
  for f in .github/agents/*.agent.md; do
    cp "$f" ".github/chatmodes/$(basename "$f" .agent.md).chatmode.md"
  done
  ```
- **Skills** are read from `.github/skills/`, and also `.claude/skills/` or `.agents/skills/`
  if you want them shared across tools. `~/.copilot/skills/` is the *personal* location on
  your machine — that one is per-developer, not per-repo, so it can't be committed.

### Why the loading rules matter for cost

That right-hand column is the whole cost design. `copilot-instructions.md` is billed on
every single request, so it stays short. Agents, prompts, and skills cost nothing until
they're used, so detail belongs there — which is why the long guidance sits in
`.github/skills/token-budget/SKILL.md` and not in the instructions file.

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
