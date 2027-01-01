---
name: review
description: Review an existing diff or change against requirements and repository standards. Use when asked to find actionable regressions or review a change without fixing it.
---

# Review a change

Read the [communication guidance](../../references/communication.md) at the start.

1. Identify the change and its base, requirements, and applicable repository instructions. If any are unavailable, state what could not be assessed.
2. Read the diff and relevant surrounding code, callers, and tests. Compare behavior with the requirements and documented standards. Follow dependencies across boundaries when needed.
3. Check plausible regressions, affected error paths, and new behavior or user-visible steps without support in requirements, contracts, or established patterns. Validate findings against available evidence. Separate pre-existing issues from regressions and documented violations from optional style judgments. Do not invent findings.
4. Report actionable findings first, with severity, location, scenario, and supporting evidence. If none are found, say so in a sentence or two and name only gaps that could hide a defect. A review by the authoring agent is not independent. Follow higher-priority client and project rules. Delegate a named, bounded review when an independent review is required or a substantial investigation needs separate context; otherwise review directly.

Do not edit or automatically fix the change unless the user asks. Never reply to PR comments.
