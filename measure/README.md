# Did the kit actually save money?

Three steps. About 30 minutes. You need VS Code and one repo.

---

## Step 1 — find the credit counter

In the Copilot Chat input box, bottom-left, there's a small **context window control**.
Click it. A popover shows:

    Session cost:     0.42 credits
    Context window:   48,300 tokens

That session cost is the only number you need. (Hovering a single reply shows that one
turn's cost, and the Status Bar shows your monthly allowance % — neither is needed here.)

**Try it now** before doing anything else. If you can't find that number, nothing below works.

---

## Step 2 — run each task twice

Pick 3 real tasks from your repo. One you'd ask Copilot to *explain*, one *bug* to fix,
one *UI* change. Then for each task:

```
git checkout <clean commit>     # same starting point every time
```

**Run A — kit off.** Delete or rename `.github/copilot-instructions.md` and
`.github/agents/`. Open a **brand new chat**. Paste your prompt. Let it finish.
Write down the session cost.

**Run B — kit on.** Put the kit files back. Open a **brand new chat**. Select the matching
agent from the dropdown (`explain` / `bugfix` / `ui`). Paste **the exact same prompt**.
Write down the session cost.

Three rules, and the whole thing is worthless if you break them:

1. **New chat every single run.** An old chat carries its history into every new message,
   and you pay for that history again each turn. Reusing one makes run B look artificially
   expensive.
2. **Identical prompt, word for word.** Copy-paste it. Don't improve it on the second run.
3. **Same files open in the editor.** Open tabs get pulled into context and billed.

---

## Step 3 — get the number

Type your six numbers into `quick.csv`:

```csv
task_id,task_type,arm,model,session_credits
1,explain,A,sonnet,0.42
1,explain,B,mini,0.06
2,bugfix,A,sonnet,1.90
2,bugfix,B,sonnet,0.72
3,ui,A,sonnet,0.77
3,ui,B,sonnet,0.49
```

`A` = kit off, `B` = kit on. Then:

```bash
python3 analyze.py quick.csv
```

```
 task type        A cred    B cred    change   model
----------------------------------------------------------------
    1 explain       0.42      0.06    -85.7%   sonnet -> mini *
    2 bugfix        1.90      0.72    -62.1%   sonnet
    3 ui            0.77      0.49    -36.4%   sonnet

overall
  total credits      3.09 -> 1.27   (-58.9%)
  mean per-task      -61.4%
```

Negative = cheaper with the kit. Done.

---

## Reading it honestly

**The `*` matters.** It marks tasks where the model changed between runs. That saving came
from using a cheaper model, not from the prompts — two different things, and only one of
them survives if someone switches the model back.

**Did you get the same quality?** If run B produced a worse fix, you didn't save money, you
bought less. Check the output, not just the number.

**3 tasks is a smoke test.** The script says so. It's enough to see whether you're on the
right track, not enough to put in a slide. For that, use 8+ tasks — `BENCHMARK.md` has the
stricter protocol and `results.csv` has the fuller template.

**A positive number is useful too.** If the kit costs *more*, the usual cause is an
instructions file that grew too long — it's re-sent and re-billed on every single message.

---

## Later: is it working for the whole team?

`fetch-usage.sh` pulls per-user credit totals from the GitHub API (needs org owner access).
Read `NORMALIZE.md` first — comparing this month's total to last month's proves nothing,
because the amount of work changed too. You compare **credits per merged PR**, not credits.
