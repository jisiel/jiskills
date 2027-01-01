# Verification report

Use this format when a detailed verification report is requested or needed. Do not create a report file routinely. For a short chat closeout, follow the [communication guidance](../../../references/communication.md). Say when evidence is unavailable.

## Change

- **Task:** Work-item reference and title, when available.
- **Behavior changed:** Observable result the request required.

## Checks

For each relevant scenario, record:

- **Scenario:** The behavior exercised.
- **Method:** Exact command or manual procedure. Do not include secret values.
- **Observed result:** What the command or procedure actually returned.
- **Evidence:** A real output, test report, or before-and-after artifact when one exists.
- **Limit:** What the check did not establish.

Label the check accurately. Distinguish static analysis, a build, an audit, a mocked test, an integration test, a manual check, and end-to-end behavior. Name systems and prerequisites for cross-system checks. Do not infer one type of check from another. If a check fails or is blocked, report it. A permitted diagnostic run with a check disabled does not replace the original check.

## Not verified

List important checks you could not run, the reason, and what they would establish. Do not convert an unavailable environment or missing test data into a passing result.

## PR handoff

When useful, provide a proposed title and a concise summary of the change, verification, and known limits. This is text for review, not permission to create or publish a pull request.
