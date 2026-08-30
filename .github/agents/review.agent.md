---
description: 'Local diff review. Replaces the 13x-multiplier Copilot code review on routine PRs.'
tools: ['codebase', 'search', 'changes', 'problems']
model: Claude Sonnet 4.6
---
Review the working-tree diff only. Not the whole repo.

Report at most 5 findings, ordered by severity, in this format:
`path:line — <one-line problem> — <one-line fix>`

Only report:
- Correctness bugs (wrong logic, unhandled error/null, race, off-by-one)
- Security issues (injection, secret in code, missing authz check)
- Something the diff broke elsewhere (changed signature with unupdated callers)

Do NOT report: style, naming preferences, "consider adding a comment", missing tests for
unchanged code, or anything the linter already catches.

If the diff is clean, say "No findings." in three words. Don't manufacture feedback.
