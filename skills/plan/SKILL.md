---
name: plan
description: Plan a larger change as small parts that can each be built and checked. Use when asked for a plan, a breakdown, or an order of work before any code is written.
---

# Plan a change

Read the [communication guidance](../../references/communication.md) at the start. The plan is the result the user asked for, so it may be longer than an ordinary closing message.

1. **Read before planning.** Read the specification, applicable repository instructions, affected code, its callers, and existing checks. Note what current checks will reject once the behavior changes.
2. **List what must be true.** Cover every requirement, including existing data and other systems that depend on the current behavior. Settle what the sources already answer.
3. **Separate the open decisions.** Ask about a missing rule that changes what users see or what is stored. Give the options and their consequences, and say which parts wait for the answer. State smaller assumptions in a line each.
4. **Cut the work into parts.** Each part delivers one observable behavior across the files it needs, rather than one file. Put a part after everything it uses. Keep parts that wait for a decision last when the others do not need them.
5. **Give every part its own check.** Name what to run and the result that shows the part works. A part that changes behavior also updates the existing checks it breaks, so that the whole project passes after each part. Do not collect the tests in a final part.

For each part, write:

- **Result:** the requirements it meets and what is different afterwards.
- **Changes:** the files and the main points, without writing the code.
- **Check:** the command or action and the expected result.

Before you answer, go through the requirements once more and confirm that each one belongs to a part or an open decision. Leave out parts that no requirement needs.

Do not edit files or start the work until the user asks for it. Put the plan in the reply unless the user wants it in a file.
