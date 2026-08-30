---
applyTo: "**/*.{test,spec}.{ts,tsx,js,py}"
---
- One behavior per test. No snapshot tests unless the file already uses them.
- Reuse existing fixtures/factories. Don't invent a new setup helper.
- Don't add tests for code you didn't change.
