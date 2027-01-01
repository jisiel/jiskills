---
name: verify
description: Verify an existing change against its requirements using available project checks. Use when asked to test or validate a change without implementing it.
---

# Verify a change

Read the [communication guidance](../../references/communication.md) at the start.

1. Read the requirements, applicable repository instructions, changed files or diff, and relevant surrounding code. If a base or requirement is unavailable, state the limit rather than inventing one.
2. Identify or derive checks from verified project instructions, manifests, scripts, CI, or tool help. Identify runtime prerequisites and affected scenarios, including relevant no-match, successful empty or partial results, and external failures. Select checks by risk and availability.
3. Run safe checks within granted permissions. Do not edit product code as a side effect of verification. Respect shared state, credentials, process and port collisions. Capture comparable UI screenshots only when both the environment and baseline are available.
4. Report observed results and meaningful gaps in the closeout. Distinguish runtime, build, mocked tests, integration, audit, and acceptance. Separate no-match from service failure and partial results. Distinguish executed checks from denied or unrun checks; reading code or a script does not prove a check result. Open the [verification report](../implement/references/verification-report.md) format only when the user asks for a detailed or written report.

If a build or audit fails, report the observed failure. If permission prevents execution, report it as not run. Run a diagnostic variant with a check disabled only when the user asks for it or it answers a question you can name. It is an exception, not a full pass. Do not persistently disable checks without a specific decision.
