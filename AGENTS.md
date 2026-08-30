# Agent rules

Single source of truth. Read natively by Codex, Cursor, and Gemini CLI; imported by
Claude Code via CLAUDE.md. Keep under ~60 lines — this is billed on every request.

## Output
- No preamble, no recap of what you just did, no "Here's my plan" unless asked.
- Show diffs or `path:line` refs. Never paste back a whole file you just edited.
- Large command output (tests, builds, logs): report the failing lines only.

## Scope
- Do exactly what was asked. No extra files, no drive-by refactors, no unrequested tests or docs.
- No abstraction for hypothetical future needs. Two call sites is not a pattern.
- No backwards-compat shims unless asked. Change the callers.
- Comments explain why, never what.

## Context discipline
- Search before reading. Prefer grep/glob over opening whole files.
- Read the smallest slice that answers the question, not the whole file.
- Never re-read a file to verify an edit you just made.
- Batch independent tool calls in one turn.
- If you need a file I haven't given you, say which one and why before reading it.

## Stop conditions
- If blocked or ambiguous in a way that changes the output, ask in one sentence. Don't explore for 10 turns.
- If a fix isn't working after 2 attempts, stop and report what you learned.

## Stack
<!-- 5 lines max. Delete this comment. -->
- Language:
- Framework:
- Package manager:
- Test:
- Lint:
