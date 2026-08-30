#!/usr/bin/env python3
"""Paired A/B analysis of results.csv. Stdlib only.

  python3 analyze.py [results.csv]

Arm A = no kit, Arm B = kit. Pairs rows by task_id and reports per-task change,
per-type rollup, and an exact sign test so you don't over-read 8 samples.
"""
import csv, sys, math
from collections import defaultdict

METRICS = ["session_credits", "context_tokens", "turns", "tool_calls", "wall_clock_sec"]


def load(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            r.setdefault("task_type", "task")
            if not r.get("task_id"):
                continue
            rows.append(r)
    return rows


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def sign_test(better, total):
    """Two-sided exact binomial p under H0: p=0.5."""
    if total == 0:
        return None
    k = max(better, total - better)
    tail = sum(math.comb(total, i) for i in range(k, total + 1))
    return min(1.0, 2 * tail / 2 ** total)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "results.csv"
    rows = load(path)

    arms = defaultdict(dict)
    types = {}
    models = defaultdict(dict)
    for r in rows:
        arms[r["task_id"]][r["arm"].strip().upper()] = r
        types[r["task_id"]] = r["task_type"]
        models[r["task_id"]][r["arm"].strip().upper()] = (r.get("model") or "").strip()

    complete, incomplete = [], []
    for tid, pair in sorted(arms.items(), key=lambda kv: int(kv[0])):
        if "A" in pair and "B" in pair and num(pair["A"]["session_credits"]) is not None \
           and num(pair["B"]["session_credits"]) is not None:
            complete.append(tid)
        else:
            incomplete.append(tid)

    if incomplete:
        print(f"! skipping incomplete tasks: {', '.join(incomplete)}\n")
    if not complete:
        print("No complete A/B pairs. Fill in session_credits for both arms.")
        return

    mixed = [t for t in complete if models[t].get("A") != models[t].get("B")]

    print(f"{'task':>5} {'type':<8} {'A cred':>9} {'B cred':>9} {'change':>9}   model")
    print("-" * 64)
    deltas = []
    for tid in complete:
        a, b = num(arms[tid]["A"]["session_credits"]), num(arms[tid]["B"]["session_credits"])
        pct = (b - a) / a * 100 if a else float("nan")
        deltas.append((tid, types[tid], pct))
        flag = " *" if tid in mixed else ""
        ma, mb = models[tid].get("A", "?"), models[tid].get("B", "?")
        mdl = ma if ma == mb else f"{ma} -> {mb}"
        print(f"{tid:>5} {types[tid]:<8} {a:>9.2f} {b:>9.2f} {pct:>8.1f}%   {mdl}{flag}")

    print()
    if mixed:
        label = "task" if len(mixed) == 1 else "tasks"
        print(f"* {label} {', '.join(mixed)} changed model between arms — that saving is model")
        print("  routing, not prompt discipline. Report it separately.\n")

    by_type = defaultdict(list)
    for tid, ttype, pct in deltas:
        by_type[ttype].append(pct)
    print("by task type (mean change in credits):")
    for ttype, vals in sorted(by_type.items()):
        print(f"  {ttype:<8} {sum(vals)/len(vals):>8.1f}%   (n={len(vals)})")

    pcts = sorted(p for _, _, p in deltas)
    n = len(pcts)
    mean = sum(pcts) / n
    median = pcts[n // 2] if n % 2 else (pcts[n // 2 - 1] + pcts[n // 2]) / 2
    tot_a = sum(num(arms[t]["A"]["session_credits"]) for t in complete)
    tot_b = sum(num(arms[t]["B"]["session_credits"]) for t in complete)
    better = sum(1 for p in pcts if p < 0)
    p = sign_test(better, n)

    print()
    print("overall")
    print(f"  total credits      {tot_a:.2f} -> {tot_b:.2f}   ({(tot_b-tot_a)/tot_a*100:+.1f}%)")
    print(f"  mean per-task      {mean:+.1f}%")
    print(f"  median per-task    {median:+.1f}%")
    print(f"  cheaper with kit   {better}/{n} tasks   (sign test p={p:.3f})")

    print()
    for m in METRICS[1:]:
        va = [num(arms[t]['A'].get(m)) for t in complete]
        vb = [num(arms[t]['B'].get(m)) for t in complete]
        if any(v is None for v in va + vb):
            continue
        sa, sb = sum(va), sum(vb)
        chg = (sb - sa) / sa * 100 if sa else float('nan')
        print(f"  {m:<16} {sa:>10.1f} -> {sb:>10.1f}   ({chg:+.1f}%)")

    print()
    if n < 8:
        print("n < 8: treat this as a smoke test, not evidence. Add tasks.")
    elif p is not None and p > 0.10:
        print("Not distinguishable from noise. Run more tasks before claiming a win.")
    elif mean > 0:
        print("Kit is COSTING more. Check: is an instructions file oversized, or is a chat")
        print("mode forcing extra clarification rounds?")
    else:
        print(f"Kit reduces credits ~{abs(mean):.0f}% per task on this set.")
        print("Sanity-check that 'outcome' quality is equal in both arms before you trust it.")


if __name__ == "__main__":
    main()
