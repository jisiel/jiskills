# Where the ideas come from

jiskills borrows ideas from three libraries and uses its own wording. Read this before you add or remove a rule, and update it when you do. The reasons for leaving something out follow from the goal: few questions, few tokens, and fairly simple systems.

## pstack

By Lauren Tan, [for Cursor](https://github.com/cursor/plugins/tree/main/pstack). We mainly read Michael Denyer's port for Copilot and other agents: [poteto-mode](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/poteto-mode/SKILL.md) and its [feature playbook](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/poteto-mode/playbooks/feature.md).

| Idea we use | Where |
|---|---|
| State the goal and make the smallest change that meets it | `implement` |
| Use what the project already says before asking, and make reversible choices without asking | `implement` |
| Split work into small units that each end in a check | `plan`, `implement` |
| Report only what was observed | `verify`, `implement` |
| Let the risk decide how closely to look | `review` |
| Choose the strongest fix first, prove a new check on the real mistake, and never edit installed copies (from `correct` and `reflect`) | `retro` |

| Left out | Why |
|---|---|
| Required designer, implementer, and comment reviewer | Each extra agent costs tokens, and small changes rarely need one |
| Hooks and model sheets | More to set up, and they depend on the client |
| The full feature workflow | Direct work is enough for most of our tasks |

## Matt Pocock's skills

We read [implement](https://github.com/mattpocock/skills/blob/main/skills/engineering/implement/SKILL.md), [tdd](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md), [code-review](https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review/SKILL.md), [writing-for-agents](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL.md), [skill mechanics](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL-MECHANICS.md), and `retro`.

| Idea we use | Where |
|---|---|
| Let each part deliver something a user can observe, across files | `plan`, `implement` |
| Test observable behavior | `implement` |
| Keep requirements and coding standards as separate questions | `review` |
| Trace each proposal to a moment, and connect an existing check before writing a new one | `retro` |
| Keep each skill focused and link to shared guidance | All skills, `references/communication.md` |

| Left out | Why |
|---|---|
| Mandatory interviews and approval of test boundaries | They stop the work to ask |
| Parallel reviewers | They cost tokens; `implement` may use one for a risky change |
| Commits on the current branch | `implement` uses a branch of its own, so the default branch stays clean |

## Addy Osmani's agent-skills

We read [incremental implementation](https://github.com/addyosmani/agent-skills/blob/main/skills/incremental-implementation/SKILL.md), [review](https://github.com/addyosmani/agent-skills/blob/main/skills/code-review-and-quality/SKILL.md), [debugging](https://github.com/addyosmani/agent-skills/blob/main/skills/debugging-and-error-recovery/SKILL.md), [constraints](https://github.com/addyosmani/agent-skills/blob/main/skills/constraint-driven-development/SKILL.md), [operating behaviors](https://github.com/addyosmani/agent-skills/blob/main/skills/using-agent-skills/SKILL.md), and the [adoption guide](https://github.com/addyosmani/agent-skills/blob/main/docs/adoption-guide.md).

| Idea we use | Where |
|---|---|
| Order the work so that the project still runs after each part | `plan` |
| Protect existing code, and treat no match, partial results, and errors as different things | `implement` |
| Use the project's own checks, and say when one could not run | `verify` |
| Put risk before cosmetic remarks | `review` |
| Name the skill text that misled the agent (from the skill-gap report) | `retro` |

| Left out | Why |
|---|---|
| Fixed quotas for lines or test coverage | A number says little about whether a small change is right |
| A full lifecycle that every task must follow | Too many steps for simple tasks |
