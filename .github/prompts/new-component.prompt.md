---
mode: 'agent'
description: 'Create one UI component, reuse-first'
---
Create a component: ${input:description}

First grep the components directory for an existing one that covers this — if one exists,
extend it instead and tell me. Otherwise read exactly one sibling component to match
conventions, then write the single component file. No tests, no stories, no new deps.
