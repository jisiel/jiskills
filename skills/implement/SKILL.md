---
name: implement
description: Implement a described task, story, ticket, or specification in an existing codebase, from reading it to a checked result. Use when asked to build or change software from a request or work-item reference.
---

# Implement a task

Take the request all the way to a checked change without stopping for approval. Make the small choices yourself and say which ones you made. Read the [communication guidance](../../references/communication.md) at the start.

1. **Read the task and the code.** Read the applicable agent instructions, the task material, the affected code, its callers, contracts, and tests. List what must be true afterwards. Use these sources to settle what they already decide, and do not ask the user to repeat it.
2. **Sort the open choices** as described below.
3. **Plan work that has several parts.** Let each part deliver one observable behavior, come after everything it uses, and have its own check. Then start building; the plan does not need approval.
4. **Make the smallest complete change.** Follow existing patterns, callers, and error handling, and keep the interface where the requirements allow. Cover empty, missing, failed, and partial results where they apply. Keep identifiers as strings with their zeroes, hyphens, and spaces unless a source says otherwise.
5. **Check each part as you build it.** Add tests for observable behavior and update the checks that the change breaks. Find commands in the project's instructions, manifests, scripts, or CI. Settle a question by running something when that is quicker than reasoning or asking. After two failed attempts that rest on the same assumption, test the assumption.
6. **Run the real thing** where you safely can, not only the tests.
7. **Review the diff once** against the list from step 1. Fix what you find, remove unrelated edits and secrets, and rerun the checks this affects. Do not revert others' work.
8. **Hand off** in one short message. Name each choice you made and the one alternative worth knowing. Use the [verification report](references/verification-report.md) format only when the user asks for a detailed or written report.

Work directly. Only for a risky change, you may ask one reviewer with fresh context. Pushing, pull requests, merging, deploying, and messages or comments to others need an explicit request.

## Commits

When the checks pass, commit the change without asking, on a branch of its own. On the default branch, create a short-named branch first; on a working branch, commit there. Stage only your own changes, by path. Leave the user's uncommitted work out and untouched, and if you cannot separate it from yours, do not commit. Follow the repository's commit format and name the branch in the closing message. Commit messages and PR descriptions contain only a summary and what changed: do not name the requester, mention the assistant, or add attribution lines, unless the repository requires them.

Do not commit when the project's instructions forbid it, or initialize a repository where there is none.

## Open choices

When the sources leave a choice open and it is cheap to undo, take the simplest option that fits the existing code and build it. This includes visible details such as order, limits, wording, and layout.

Ask first when a wrong choice is costly or hard to undo:

- deleting or migrating data
- money, permissions, or security
- messages to real people, or changes in production
- breaking a contract that others depend on
- two readings of the task that would give entirely different products

Finish everything the question does not affect, then ask all questions in one message, with the options and what each leads to. Leave the affected behavior as it is; do not build it on a guessed rule.

Whatever you choose, never show a failure as an empty or successful result. Do not edit requirement or contract documents unless the task asks for it; if one is out of date after your change, say so.

## Bug reports

- Before editing, run something that fails in the way the user described. If you cannot reproduce it, say what you tried and label the cause as unconfirmed.
- Trace the symptom to the place that first goes wrong, and check other code that shares that cause.
- Where the project has tests or a check script, add a regression case and see it fail on the old code.

## Evidence

- Say a check passed only after seeing its result. Name what was not run and why. A mocked test is not an integration test, and a build does not prove runtime behavior.
- For UI changes, compare before and after screenshots when you can run the environment safely.
- Before a check, consider shared state, credentials, and ports. Do not run state-changing checks against shared systems or install tools without permission.
- Keep secrets and sensitive data out of commands, logs, and reports.
