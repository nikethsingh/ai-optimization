@AGENTS.md

## Claude Code specifics
- Use a subagent for anything that requires reading more than ~5 files. Subagent context is
  discarded on return, so exploration doesn't pollute (and re-bill) the main thread.
- Don't run the full test suite to check one change.
