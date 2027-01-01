# jiskills

Skills for one person or a small team that builds fairly simple systems and wants the agent to do most of the work alone, without spending many tokens. Describe a task, and `implement` takes it to a checked change in one go. It makes the small choices itself and tells you which ones, and asks only when a wrong guess would be costly. For a large team with a large codebase, a heavier workflow such as pstack may fit better.

This plugin for GitHub Copilot, Claude Code, and Grok Build (including the desktop app formerly named Cursor) has five independent entry points:

- `plan` breaks a larger change into parts that can each be built and checked, without writing code.
- `implement` does a whole task: reads, plans when needed, builds, checks, reviews its own diff, and commits on a branch of its own.
- `verify` verifies an existing change without editing product code.
- `review` reviews an existing change without fixing it or replying to PR comments.
- `retro` looks back at what went wrong and proposes how to avoid it next time.

The skills share a short [communication guide](references/communication.md). Unless higher-priority instructions say otherwise, the agent acknowledges the task briefly, works without routine progress narration, and reports the result. It reports blockers, necessary decisions, and material scope or risk changes as they arise. Client-generated status messages are outside the skill's control.

## How a task runs

1. You describe the task or point to it, and invoke `implement`.
2. The agent reads the code and settles what the project already decides. Work with several parts gets a short plan that does not wait for approval.
3. It builds and checks each part, runs the real thing where that is safe, and reviews its diff once.
4. It commits on its own branch, never on the default branch, and leaves your uncommitted work alone. It does not commit if the project's instructions forbid it.
5. You get one short message: the result, the choices it made with the main alternative, and what was not checked.

| The open choice | What the agent does |
|---|---|
| Cheap to undo, such as order, limits, wording, or layout | Takes the simplest option, builds it, and names it |
| Costly or hard to undo: deleting or migrating data, money, permissions, security, messages to real people, production, or a contract that others depend on | Finishes everything else, then asks in one message |

Pushing, pull requests, merging, and deploying always wait for you. The other skills work on their own when you want only a plan, a check, a review, or a look back.

## Learn from mistakes

When something goes wrong, say so in the same conversation, for example "this must not happen again" or "what should we learn from this?", or invoke `retro` by name. The agent points to what happened, looks for the cause, and proposes at most three changes: a check, a rule in the project, or a new wording in a skill. Nothing changes until you choose. If you correct the same thing twice, the other skills end with a one-line offer to do this, and do not start it themselves.

`retro` uses only the current conversation and material you point to. To improve a jiskills skill, change it in this repository rather than in the installed copy, add a case to `evals/cases.py` that fails with the old text, and raise the version.

## Clients

All clients load the same `skills` directory. Only the manifest location differs:

| Client | Manifest |
|---|---|
| GitHub Copilot CLI | Root `plugin.json`, from [Agent Plugins 1.0](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating) |
| Claude Code | [`.claude-plugin/plugin.json`](https://code.claude.com/docs/en/plugins/manifest-reference) |
| Grok Build desktop app, formerly Cursor | Root `plugin.json`, as an [Agent Plugin](https://docs.grok.com/build/agents-window/reference/plugins) |
| Grok Build terminal (`grok`) | Either manifest |

Keep the two manifests identical except for `$schema`, which only the root file has. The checker enforces this. The plugin has no hooks, agents, or global configuration. It is licensed under the [MIT License](LICENSE).

## Try it in Copilot CLI

To check discovery, open PowerShell in the plugin directory containing `plugin.json` and run:

```powershell
copilot --plugin-dir .
```

Run `/skills list` in that session and confirm that `plan`, `implement`, `verify`, `review`, and `retro` from `jiskills` appear. This discovery check starts in the plugin directory, not in a product repository.

To implement a task, open PowerShell in the code repository and run `copilot --plugin-dir` followed by the plugin directory's actual absolute path. Quote the path if it contains spaces. Then request a task, for example: "Use the jiskills implement skill to implement this story." Restart the CLI after changing plugin files. `--plugin-dir` loads the directory for that invocation and does not install it.

Other plugins may have skills with the same names, including `verify`. Specify the `jiskills` plugin when requesting a skill and check which skill the client loads. Name resolution can differ between clients.

The [Copilot app documentation](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) describes adding a marketplace and installing its plugin through **Customize**. This folder is also a marketplace; see [Share with colleagues](#share-with-colleagues). The app has not been tested. No global installation is needed for the CLI trial.

## Try it in Claude Code

To check the manifest and discovery, open PowerShell in the plugin directory and run:

```powershell
claude plugin validate .
claude --plugin-dir . plugin details jiskills
```

The second command should list the skills `implement`, `plan`, `retro`, `review`, and `verify`. Validation warns that no author or icon is set; neither is needed to load the plugin.

To implement a task, open PowerShell in the code repository and run `claude --plugin-dir` followed by the plugin directory's absolute path, quoted if it contains spaces. Invoke the skills with the plugin prefix: `/jiskills:plan`, `/jiskills:implement`, `/jiskills:verify`, `/jiskills:review`, or `/jiskills:retro`. Without the prefix, a name such as `/verify` can select another skill. Run `/reload-plugins` after changing plugin files. The flag loads the plugin for that session and does not install it.

## Try it in Grok Build

Cursor was [renamed Grok Build](https://grokmag.com/news/cursor-is-now-grok-build/) on November 30, 2026. The desktop app and the `grok` terminal client load local plugins from different places, so set up each one you use.

**Terminal.** In PowerShell in the plugin directory, run:

```powershell
grok plugin validate .
grok plugin install . --trust
grok inspect
```

`grok inspect` should list the five skills with `plugin: jiskills`. The installation copies the whole folder, including any local trial folders, for your user account. After changing plugin files, run `grok plugin uninstall jiskills --confirm` and install again. Use `/plan`, `/implement`, `/verify`, `/review`, or `/retro`; if a name is ambiguous, use the qualified form, such as `/jiskills:review`.

**Desktop app, formerly Cursor.** The app loads local plugins from `.cursor\plugins\local` in your home folder and [skips links that point elsewhere](https://docs.grok.com/build/agents-window/plugins), so copy the files. In PowerShell in the plugin directory, run:

```powershell
$target = Join-Path $HOME ".cursor\plugins\local\jiskills"
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item plugin.json, LICENSE, README.md, .claude-plugin, references, skills $target -Recurse -Force
```

Restart the app or run **Developer: Reload Window**, then confirm the five skills under **Customize**. Invoke them in chat with `/plan`, `/implement`, `/verify`, `/review`, or `/retro`. Copy the files again after changing the plugin. An Enterprise administrator may need to allow local plugins.

## Share with colleagues

The repository that holds this folder at its root works as a plugin marketplace through `.claude-plugin/marketplace.json`. Colleagues need read access to it. Run:

```text
claude plugin marketplace add jisiel/jiskills
claude plugin install jiskills@jiskills

copilot plugin marketplace add jisiel/jiskills
copilot plugin install jiskills@jiskills
```

Version 0.2.0 was installed this way from a local folder: with Claude Code 2.1.358 on Linux and Windows, and with Copilot CLI 1.0.129 on Linux. Installation from a hosted repository has not been tested. Raise `version` in both `plugin.json` files for each release, because Claude Code keeps users on the version they have until it changes.

## Compare workflows

Other workflow packages can still activate when you invoke a jiskills skill. For example, pstack can be triggered by its SessionStart hook or by an existing instruction. For a controlled CLI trial, use a separate temporary `COPILOT_HOME` and load this plugin with `--plugin-dir`. Keep the target repository's applicable instructions and any permissions and tracker access needed for the task. An isolated configuration may lack authentication or integrations; do not copy credentials into it. Confirm the session's loaded skills and instructions before interpreting the result. Do not remove or change global plugins or instructions for a trial.

Compare runs only when their base revision, model, permissions, task, and evaluation criteria match. A single pilot does not establish a cost or time saving.

## Project instructions

The skill reads the target project's applicable agent instructions and local documentation. It does not install or replace them. Configure those instructions through the normal mechanism for the target client, such as `.github\copilot-instructions.md` for Copilot, `CLAUDE.md` for Claude Code, or `AGENTS.md` for Grok Build. For example, one of these files can contain:

```markdown
# Project instructions

Use the existing test commands in this project's README.
Keep user-visible errors consistent with nearby code.
```

The example is illustrative, not a substitute for the target project's actual conventions. Read the project's setup instructions before running checks. Do not copy private instructions into this plugin.

## Validate

With Python 3.9 or later, from the plugin directory in PowerShell:

```powershell
python -B .\scripts\check_plugin.py
python -B -m unittest discover -s tests -p "test_*.py" -v
```

The checker validates the manifest fields used by this plugin against a documented subset, confirms that the Claude Code manifest matches the root manifest, checks the skill's simple frontmatter and relative Markdown links, and scans shipped Markdown and manifest text for a few sensitive patterns. It is not a full JSON Schema validator or a complete secret scanner. The tests exercise valid and intentionally invalid plugin copies in temporary directories.

The [behavior cases](tests/behavior-cases.md) describe what good work looks like. `evals/cases.py` holds 26 small repositories, most of them based on these cases, and `evals/run.py` runs and grades them:

```powershell
python -B .\evals\run.py run --out $env:TEMP\projects-a1 --arms plain,auto,named --runs 2
python -B .\evals\run.py report $env:TEMP\projects-a1
```

`plain` has no plugin, `auto` loads it without naming a skill, and `named` invokes the matching skill and leaves out cases that no skill covers. This starts real model sessions on your account, and Claude Code must be signed in for terminal use. Without that, `run.py prepare` creates the repositories and `run.py grade` checks the result of a session you ran another way. Read the replies as well as the score: the reply checks are simple text patterns. For the two planning cases they only show that each topic is mentioned; whether every part has its own check must be read. [Results and earlier trials](tests/trial-history.md) are kept separately.

Checks cannot supply missing credentials, test data, runtime services, or approval to change shared state. Run a pilot on a real, safely scoped story with its actual repository instructions and environment before relying on the skill. Record runtime discovery, the task outcome, and any unverified systems.

For extensions to an existing flow, `implement` preserves the interface where requirements allow. It does not edit requirement or contract documents unless the task asks for it, and never shows a failure as an empty or successful result.

## Source map

The original prototype used original wording. This revision also uses original wording and adapts ideas rather than copying source text.

| Source | Adapted idea | Omitted |
|---|---|---|
| Lauren Tan's [pstack for Cursor](https://github.com/cursor/plugins/tree/main/pstack) and Michael Denyer's [poteto-mode port](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/poteto-mode/SKILL.md), including its [feature playbook](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/poteto-mode/playbooks/feature.md) and verification principles. Denyer adapts and extends pstack for Copilot and other agents. | `implement`: goal, smallest change, requirement fulfillment, use of project evidence before asking, and reversible choices made without asking. `plan`: small units that each end in a check. `verify`: observed evidence. `review`: risk-based scrutiny. `retro`, from `correct` and `reflect`: the strongest fix first, a check proven on the real mistake, and no edits to installed copies. We use direct work when appropriate rather than the port's full feature workflow. | Required designer, implementer, and comment reviewer; hooks and model sheets. |
| Matt Pocock's [implement](https://github.com/mattpocock/skills/blob/main/skills/engineering/implement/SKILL.md), [tdd](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md), [code-review](https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review/SKILL.md), [writing-for-agents](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL.md), and [skill mechanics](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL-MECHANICS.md). | `plan`: parts that deliver observable behavior across files. `implement`: observable behavior and requirement alignment, with questions only for costly decisions the project evidence does not settle. `verify`: a focused entry and shared reporting reference. `review`: requirements and standards as separate concerns. `retro`, from `retro`: each proposal traced to a moment, and existing checks connected before new ones. The shared communication reference uses conditional local pointers; the source does not establish our status-message policy. | Mandatory interviews, seam approvals, parallel reviewers, and automatic commits. |
| Addy Osmani's [incremental implementation](https://github.com/addyosmani/agent-skills/blob/main/skills/incremental-implementation/SKILL.md), [review](https://github.com/addyosmani/agent-skills/blob/main/skills/code-review-and-quality/SKILL.md), [debugging](https://github.com/addyosmani/agent-skills/blob/main/skills/debugging-and-error-recovery/SKILL.md), [constraints](https://github.com/addyosmani/agent-skills/blob/main/skills/constraint-driven-development/SKILL.md), [operating behaviors](https://github.com/addyosmani/agent-skills/blob/main/skills/using-agent-skills/SKILL.md), and [adoption guide](https://github.com/addyosmani/agent-skills/blob/main/docs/adoption-guide.md). | `plan`: an order that leaves the project working after each part. `implement`: coherent slices, existing-code protection, and distinct treatment of no-match, partial results, and errors. `verify`: project checks and honest blocked-check reporting. `review`: risk and severity over cosmetic preferences. `retro`, from the skill-gap report: naming the skill text that misled the agent. Shared operating behaviors informed our separate communication guide, not an identical status policy. | Universal line or coverage quotas and a mandatory full lifecycle. |
