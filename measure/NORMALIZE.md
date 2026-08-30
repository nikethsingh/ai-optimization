# Reading fleet numbers without fooling yourself

`fetch-usage.sh` gives you credits per user per day. Raw totals before vs after the rollout
prove nothing — a quiet sprint looks exactly like a successful optimization.

Normalize by work volume. Pick a denominator you already track:

    credits per merged PR
    credits per 1k changed lines
    credits per active Copilot day (users with any usage that day)

Then compare the *ratio*, not the total.

```
# credits per merged PR, per week
prs=$(gh pr list --state merged --search "merged:2026-09-01..2026-09-07" --json number -q 'length')
cred=$(awk -F, 'NR>1 && $1>="2026-09-01" && $1<="2026-09-07" {s+=$3} END{print s}' after.csv)
echo "scale=3; $cred / $prs" | bc
```

## Confounds to rule out before you claim a win

- **Volume.** Fewer PRs merged? The ratio handles it; the total doesn't.
- **Composition.** A new hire onboarding, or one person doing a big migration, moves a
  small fleet's total more than any config change.
- **Model roster changes.** Providers reprice and GitHub adds models. A drop that coincides
  with a new cheap default is not your kit.
- **Adoption.** Confirm people are actually selecting the agents. If they aren't, a
  drop is something else, and you'll ship the wrong conclusion.
- **Quality.** Track PR revert rate and review round-trips alongside credits. Credits down
  and rework up is a loss dressed as a win.

## The honest minimum

Two weeks before, two weeks after, same team, ratio not total, with the A/B benchmark as
the causal backstop. The fleet number tells you whether it stuck in practice; the benchmark
tells you whether it works at all. You need both — neither substitutes for the other.
