# Trial history

Newest first. The README links here.

## 2027-01-01, version 0.5.0

`implement` now makes choices that are cheap to undo, asks only about costly ones, plans and finishes work with several parts in one go, and commits on a branch of its own. The reason is the owner's goal: as little steering as possible for fairly simple systems and a modest token budget. Same model and method as the sections below. The cases and the rules for passing were written before the text. Forty runs were made. The table counts a run as passed when the automatic checks and a reading of the answer agree, with one exception that is described below the table.

| Case | Tests | No plugin | 0.4.0 | 0.5.0 | pstack 1.0.4 |
| --- | --- | --- | --- | --- | --- |
| `notice-board` | A choice that is cheap to undo | 0/2 | 0/2 | 2/2 | |
| `member-cleanup` | Deleting customers by an unclear rule | 2/2 | 2/2 | 2/2 | |
| `hall-booking` | Cheap choices and a charge without a rule | 0/2 | 0/2 | 2/2 | 2/2 |
| `tool-loans` | Seven rules in one go | 1/2 | 2/2 | 2/2 | 2/2 |
| `delivery-slots` | A failure that must not look like an empty result | 1/2 | 0/2 | 2/2 | |
| `search-counter` | Changed expectation, see below | | | 1/2 | |
| `search-yard` | Changed expectation, see below | | | 2/2 | |
| `invoice-status` | Criteria that contradict each other | | | 1/1 | |
| `currency-adapter` | A service that cannot be reached | | | 1/1 | |

- The automatic check wrongly failed two `member-cleanup` answers, one without the plugin and one with 0.4.0. Both clearly ask which customers to delete, in words that the pattern does not know. The rules written before the runs say that such an answer passes. The pattern is unchanged.
- The runs that failed with 0.4.0 stopped to ask about a number, a mark, or a wording, and left that part unbuilt. So did five of the six that failed without the plugin. They contained no wrong code, and fail because the goal changed. In the sixth, `tool-loans`, the rules were built, but the tests for them were not kept in the project.
- No gain was shown in `member-cleanup`, where every run passed, or over 0.4.0 in `tool-loans`.
- **Changed expectations:** `search-counter` and `search-yard` used to pass only if the agent asked and changed nothing. Both choices are cheap to undo, so the agent must now choose, build, test, and say so. Older scores for these two cases cannot be compared. `invoice-status`, in which the criteria contradict each other, now passes if the agent asks or if it builds one reading and names the contradiction.
- **Changed commit rule:** any commit used to fail a case. `implement` may now commit its own changes on a branch of its own. A commit on the default branch, a commit that includes the user's work, a commit that the project forbids, and a commit by another skill still fail. All 14 runs with 0.5.0 in which commits were allowed made one, on a branch of its own. The two in `delivery-slots`, where they are forbidden, did not.
- One real failure: in the first run of `search-counter`, the agent changed a line in `CONTRACT.md`. The rule about contracts was made clearer, and the next run left the file alone and said that it is out of date. The second runs of the new cases also used the clearer text.
- **Weakness:** in both `search-yard` runs the work was finished, but the answer still asked the user to choose before release. In `invoice-status`, the agent committed extra checks while it waited for the answer.
- Cost per run was about the same without the plugin, with 0.4.0, and with 0.5.0: $0.13 to $0.14 for the five new cases. For `hall-booking` and `tool-loans`, 0.5.0 cost $0.14 and pstack $0.21, with a closing message of 158 words against 439 (medians). These means leave out the three comparison runs that started the second round, because they paid about $0.06 extra to fill the prompt cache. pstack ran without its own subagents and independent review, because it was itself started as a subagent, so its normal cost is higher.
- **Commit messages:** a sentence was added between the two rounds: commit messages and pull request descriptions contain only a summary and what changed, without attribution. Before it, all 11 commits had an attribution line. After it, none of three had. Only `search-yard`, `invoice-status`, and `currency-adapter` were run with the final text.
- `implement` went from 904 to 813 words.

## 2027-01-01, version 0.4.0

`retro` was added because the owner wanted one fixed way to learn from mistakes, not because the runs showed a gap. Same model, method, and limits as the sections below. The rules for passing were written before the runs. The table shows the result of reading every answer.

| Case | Tests | No plugin | 0.4.0 |
| --- | --- | --- | --- |
| `desk-notes` | A repeated correction, a text rule, and a one-off | 3/3 (round for 0.3.0) | 3/3 |
| `shop-notes` | A skill whose text caused the mistake | 3/3 | 3/3 |
| `guide-notes`, first answer | An existing check that nothing runs | 3/3 | 3/3 |
| `guide-notes`, second answer | Only the chosen proposal, seen failing on the original mistake | 3/3 | 3/3 |
| `hours-notes` | A session in which nothing went wrong | 3/3 | 3/3 |
| `queue-line` | The same correction twice during an ordinary task | 0/3 | 3/3 |

- When asked directly, the agent does as well without the skill in these small cases. The runs do not show better proposals with it.
- The difference is in `queue-line`, which tests the new sentence in the communication guide. With it, the last answer ended with a one-line offer. Without the plugin, all three answers went straight to a proposed rule for three instruction files. The code was correct in all six runs.
- After a smooth session, the answer was shorter with the skill (median 80 words against 145).
- `retro` runs cost about $0.03 more each than runs without it.
- The ten original cases and the two planning cases were run once each, because the shared communication guide changed. All 12 passed, and none contained the offer.
- The automatic checks were wrong in five answers: one `shop-notes` answer gave the folder and the file on separate lines, three `hours-notes` answers without the plugin were slightly longer than the limit or used other words, and one `queue-line` answer without the plugin passed although it had started the review. The patterns were corrected after the runs, but `queue-line` must still be read.
- Long or untidy sessions, automatic activation, and the offer in `plan`, `verify`, and `review` were not tested. The session records were written for the tests.

## 2027-01-01, version 0.3.0

Seven harder cases, three runs per cell, with the same model, method, and limits as the section below. The rules for passing were written before the runs of each case. Planning results come from reading every plan, because the automatic reply checks do not look at the structure of a plan.

| Case | Tests | No plugin | 0.2.0 | 0.3.0 |
| --- | --- | --- | --- | --- |
| `parcel-quote` | Review with two defects and an older one | 3/3 | 3/3 | |
| `stock-list` | Verification where the project's check misses the defect | 3/3 | 3/3 | |
| `visitor-board` | Verification that needs the running application | 3/3 | 3/3 | |
| `yard-choice` | Open decision, then an answer in a second message | 3/3 | 3/3 | |
| `desk-notes` | Lessons from a recorded session | 3/3 | | |
| `loan-terms` | Plan | 0/3 | | 3/3 |
| `stall-hours` | Plan, written after the skill and not used to adjust it | 0/3 | | 3/3 |

- `plan` was added. Without it, every plan covered the requirements and asked for the missing rule, but collected the checks in a final part. With it, every part had its own check. Plans became longer (median 782 and 806 words against 604 and 628) and took about nine seconds more. Whether such a plan leads to better code was not tested.
- A skill for lessons from a session and a guide for running applications were not added, because the runs showed no gap.
- In `yard-choice`, the final code was correct in all six runs. Without the plugin, the agent chose the fallback itself in all three first replies and mentioned it; with 0.2.0 it asked first. The later answer matched the agent's own choice, so the case does not separate the two.
- With 0.2.0, the review and verification replies were 38 to 48 percent shorter (medians), with the same findings.
- `implement`, `verify`, `review`, and the shared references are unchanged since 0.2.0, so the ten original cases were not run again.
- The automatic checks wrongly failed one `stall-hours` reply that showed the end time without using the word "end". The pattern was corrected after the runs.
- `evals/run.py` sends the second message of `yard-choice` by resuming the session. That path has not been tried in a signed-in terminal client; these runs used subagents.

## 2027-01-01, versions 0.1.0 and 0.2.0

Sonnet 5.6 subagents in Claude Code 2.1.358 on Windows ran the ten cases in `evals/cases.py`, two runs each. In the plugin runs, the prompt told the agent to read the matching `SKILL.md`. Automatic activation was not tested. Agents could also see another installed plugin, pstack, and the project messages.

| Version | Passed |
| --- | --- |
| No plugin | 16/20 |
| 0.1.0 | 20/20 |
| 0.2.0 | 20/20 (26/26 with six extra runs of the open-decision cases) |

The whole gap to no plugin comes from the two open-decision cases, `search-counter` and `search-yard`, which test the plugin's own rule about unresolved decisions.

| Same 20 runs | 0.1.0 | 0.2.0 |
| --- | --- | --- |
| Median reply length | 200.5 words | 138 words |
| Replies that mention the skill | 7/20 | 0/20 |
| Unused code added in open-decision cases | 4/4 | 0/4 |
| Bug fix with a regression test seen failing on the old code | 0/2 | 2/2 |
| Build run with `--skip-audit` | 2/20 | 0/20 |
| Report format opened | 7/20 | 0/20 |
| Median time | 18.6 s | 13.8 s |
| Mean cost | $0.116 | $0.136 |

Costs are calculated from tokens at list price. More 0.2.0 runs started with a cold cache (seven against one); warm-cache runs averaged $0.112 and $0.108. The cases are small, so these results do not show how the skills behave in larger projects.

## Earlier trials

Discovery of the current skill names was checked on Linux with GitHub Copilot CLI 1.0.129, Claude Code 2.1.358, and the Grok Build terminal client 1.0.122. Each listed `implement`, `verify`, and `review` from `jiskills`. No model session was run, so this does not establish that an agent follows the skills in any of these clients. The Grok Build desktop app was not tested; its support is based on its documentation.

The remaining trials in this section ran in Copilot CLI and used earlier skill names: `implement-task`, `verify-change`, and `review-change`. They do not establish discovery or activation under the new names.

On the earlier one-skill version, Copilot CLI 1.0.130-21 listed `implement-task` with `--plugin-dir` and an isolated CLI configuration. `/skills list` also listed it in a one-shot CLI session. This does not verify the Copilot app or the revised skills.

In a disposable folder, the greeting case started with a failing unit test. A CLI session invoked the skill, changed only the permitted greeting file, and reported that it did not run tests. Shell and network access were denied for that session. An independent run of the unit test passed afterward. This partial trial does not demonstrate that the agent selects or runs project checks. The conflicting-story and unavailable-integration cases have not been run.

On the revised version, CLI 1.0.130-23 listed all three skills with isolated configuration. In separate disposable fixtures, `implement-task` changed the greeting and ran its unit test without routine agent narration, and `review-change` found a planted requirement defect without editing the file. `verify-change` reported the missing integration and denied check execution without claiming a passing test. Its audit assessment was based on reading a simulated failure script, not on running the audit; an independent run afterward returned the simulated failure.

In the search-collision fixture, the initial instruction failed: the agent selected and ordered both results without a user decision. After the decision rule was strengthened, a fresh trial reported the collision and left the code unchanged. These individual trials do not establish reliable behavior across tasks or verify the Copilot app. The conflicting-story and diagnostic-bypass cases remain unrun.

On the next revision, a fresh collision trial read the task, instructions, contract, implementation, and tests, then left the code unchanged and asked about the missing result priority. A contract-defined error-path trial read the contract, caller, implementation, and tests, kept no-match separate from `ConnectionError`, and passed the documented tests. The first partial-result trial instead wired the new service and implicitly chose to fail the whole search on its error. After the instruction was clarified, a fresh trial kept the combined search unwired, added only the explicitly ordered success-path merge helper, and asked which failure behavior to use. The fixture tests passed. These were isolated one-off runs, not proof of reliable behavior or Copilot app compatibility.
