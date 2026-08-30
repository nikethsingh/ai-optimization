---
name: token-budget
description: Use when a coding-agent session is running long, context is filling up, or the user asks to reduce token/credit spend. Covers session hygiene, context trimming, and when to start fresh.
---

# Token budget

Billing is per token — input, output, and cached. Every turn re-sends the accumulated
conversation, so cost grows roughly quadratically with session length. A 40-turn session
is far more than 4x a 10-turn session.

## Session hygiene

- **Start fresh per task.** A new session for each unrelated task is the single biggest
  saving. Continuing a 30-turn session to ask an unrelated question re-bills all 30 turns.
- **Don't reuse a debugging session for the fix.** Debugging fills context with dead ends.
  Once the root cause is known, open a fresh session and state it.
- **Cap the agent loop.** `chat.agent.maxRequests` bounds runaway tool loops.

## Context trimming

- Search (grep/glob) before reading. Read slices, never whole large files.
- Never re-read a file to verify your own edit.
- Don't echo file contents back to the user; use `path:line`.
- Compress command output: run one test file, not the suite; `| tail -30` on noisy commands;
  `git diff --stat` before `git diff`.
- Turn off MCP servers you aren't using this session — their tool schemas are injected into
  every request whether or not you call them. Prefer lazily-loaded skills for occasional
  capabilities.

## Prompt shape

- Name the file and line up front. Unspecified location means the agent burns turns
  exploring, and exploration output is the most expensive thing in a session.
- State acceptance criteria once, in the first message. Corrections cost a full round trip
  of the entire accumulated context.
- Ask for diffs, not narration.

## Model routing

Match tier to task: cheapest tier for explanation, search, and formatting; mid tier for
implementation and debugging; top tier only for architecture or genuinely stuck problems.
Auto routing carries a discount on eligible plans and is a fine default.
