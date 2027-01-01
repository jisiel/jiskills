---
name: implement
description: Implement a described task, story, ticket, or specification in an existing codebase. Use when asked to build or change software from a request or work-item reference.
---

# Implement a task

Turn the request into a focused change that follows the repository's rules and existing patterns. Read the [communication guidance](../../references/communication.md) at the start.

1. **Read the task and local rules.** Read applicable agent instructions and task materials from the user's reference or connected tools. Identify the requirements and acceptance criteria before changing code. Use the actual tracker, framework, and layout.
2. **Inspect the affected area.** Start with the code the task identifies. Read relevant symbols or excerpts and follow dependencies across systems when needed. Compare relevant examples and surface material conflicts between instructions and code.
3. **Resolve what the sources already decide.** Before asking, read the task, applicable instructions, affected code, contracts, tests, and established behavior. Use those sources to settle choices they cover. Do not ask the user to repeat a rule they already define.
4. **Separate requirements from decisions.** Distinguish explicit requirements, current behavior to preserve, verified domain facts, unknowns, and scope limits in your own analysis. Preserve the existing interface and workflow where requirements allow. Make internal choices independently when they do not change observable behavior.
5. **Ask only about unresolved product choices.** A new visible control or step, changed input meaning, result definition or priority, failure or partial-result behavior, fallback, permission, side effect, cost, risk, or contract needs requirement support, an unambiguous established pattern, or a user decision. Ask only when the sources leave a material choice open. State the known facts, the missing decision, and the alternatives with their consequences. A recommendation is not approval.
6. **Keep unresolved behavior unchanged.** If the user cannot answer, block only the affected behavior and leave it unchanged. Do not wire a new flow in a way that silently chooses a default, including by letting an exception abort a combined operation. Do not add tests that lock in the disputed outcome. Continue independent work only when it cannot prejudice the decision and is useful whichever option wins. Describe code that nothing would call yet instead of adding it. After the user chooses, use that choice as a requirement. Ask again only if another material choice remains open.
7. **Choose the smallest complete change.** Identify affected normal results and, where behavior changes, empty, missing, failed, and partial external responses. Follow contracts, callers, and existing error handling. Keep no-match, successful empty or partial results, and external failures distinct. Do not turn an error into no-match or invent a successful fallback. When the task interprets identifiers, keep them as strings and preserve leading zeroes, hyphens, and internal whitespace unless a contract or requirement permits normalization. Add tests for observable behavior, not trivial implementation details.
8. **Implement and check.** Work directly unless higher-priority client or project rules require otherwise. Delegate a named, bounded task when substantial independent investigation or a required independent review needs separate context. Isolate concurrent writers. Make coherent slices and run checks affected by each slice; repeat a check only when it can provide new evidence.
9. **Verify the change.** Identify or derive commands from verified local instructions, manifests, scripts, CI, or tool help. Select checks for the changed behavior and risk. Run them within granted permissions; identify a command as run only after observing its result. Do not install tools without authorization or claim an unrun check passed.
10. **Inspect the final diff.** Confirm the changes satisfy the requirements, remove unrelated edits you introduced, and identify verification gaps. Check repository conventions and accidental secrets. Do not revert or overwrite others' work. If the user requests a commit, check applicable format and trailer rules first.
11. **Hand off.** Close with a short chat message. Open the [verification report](references/verification-report.md) format only when the user asks for a detailed or written report. Never create a commit, PR, merge, deployment, or post a comment without an explicit request and applicable permission. Never reply to PR comments.

## Bug reports

When the request describes wrong behavior, add these to the steps above:

- Before editing, run something that fails in the way the user described. If you cannot reproduce it, say what you tried and label the cause as unconfirmed.
- Trace the symptom to the place that first goes wrong, and check other code that shares that cause.
- Where the project has tests or a check script, add a regression case and see it fail on the old code before you rely on it passing.

## Verification boundaries

- Name the kind of evidence accurately. A mocked test is not an integration test. A build does not prove runtime behavior. A local check does not prove production acceptance.
- For UI changes, capture comparable before and after screenshots when you can safely run the environment. If the baseline or environment is unavailable, state that and do not imply visual verification.
- For multi-system behavior, name the systems and runtime prerequisites exercised. Report unverified systems and missing access or data.
- Use only observed evidence. Redact secrets and sensitive data from commands, logs, screenshots, and reports.
- Before running a check, assess shared state, credentials, process and port collisions. Do not alter arbitrary shared configuration or run state-changing checks against shared systems without required approval.
- Report code verification separately from whether the story is accepted or the change is live in production.
