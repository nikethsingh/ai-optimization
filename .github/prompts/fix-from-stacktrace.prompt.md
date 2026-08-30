---
mode: 'agent'
description: 'Fix a bug from a pasted stack trace with minimal exploration'
---
Fix this failure. The trace tells you the file and line — start there, do not explore first.

Stack trace / error:
${input:trace}

Steps: read the named frame, form one hypothesis, make the smallest fix, run only the test
that covers it. Report root cause in one sentence plus the diff. Stop after 2 failed attempts.
