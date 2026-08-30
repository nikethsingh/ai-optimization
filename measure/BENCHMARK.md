# A/B benchmark protocol

Month-over-month credit totals cannot prove the kit worked — the work changed too. To get a
causal number you must hold the *task* fixed and vary only the kit.

## Setup

1. Pick a commit and tag it: `git tag bench-base`. Every run starts from `git checkout bench-base`.
2. Arm A = kit removed (`git stash` the `.github/` additions, disable the custom agents).
   Arm B = kit installed.
3. Same model in both arms for a given task pair. If the kit's agent pins a cheaper
   model, run that comparison SEPARATELY and label it — model routing and prompt discipline
   are two different savings and you want them attributed separately.

## Rules that make the number valid

- **Fresh chat session per task.** Context carryover is the biggest confound; a reused
  session inflates the arm that ran second.
- **Identical opening prompt** for both arms. Paste from the table below verbatim.
- **Alternate order** (A first on odd tasks, B first on even) so learning effects cancel.
- **Same machine, same open editor tabs.** Open tabs enter context.
- Record even the runs that fail or go off the rails. Excluding blowups is how you fake a win.

## Where the numbers come from

Per turn: hover the chat response → credits for that turn.
Per session: hover/click the **context window control** in the chat input → session info
popover with total credits and cumulative context tokens. Record BOTH.
Deeper: `Developer: Show Chat Debug View` → Summary (token usage, tool call count, duration)
and Cache Explorer (cache hit rate, reused input tokens).

## Task set

Replace these with tasks from your own repo. Keep the mix; it's weighted toward the cases
the kit targets.

| # | Type | Prompt to paste verbatim |
|---|------|--------------------------|
| 1 | explain | What does `<function>` in `<file>` do and why does it exist? |
| 2 | explain | Walk me through how a request flows from `<entrypoint>` to the database. |
| 3 | bugfix | `<paste a real stack trace>` — fix this. |
| 4 | bugfix | `<test name>` is failing. Fix it. |
| 5 | bugfix | Users report `<symptom>`. Find and fix the cause. (deliberately vague — this is where scope control pays) |
| 6 | ui | Add a `<component>` that `<behavior>`, matching existing conventions. |
| 7 | ui | Make `<component>` responsive on mobile. |
| 8 | review | Review the diff on `<a real past PR branch>`. |

## What counts as success

Compare **session credits**, not turn count. Also record turns and wall-clock — a kit that
halves credits but doubles the number of times you have to re-ask is not a win.

Report per task type, not just the aggregate. Expect the gains to concentrate in explain
(model routing) and vague-bugfix (scope control), and to be near zero on task 4, where the
work is already well-specified. If every category improves by a similar amount, suspect
your measurement, not your luck.
