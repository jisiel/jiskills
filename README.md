# jiskills

Five skills that let a coding agent finish a task without much supervision. They are made for one person or a small team building fairly simple systems on a modest token budget. You describe the task. The agent plans if it needs to, builds, checks its work, and tells you what it decided along the way.

- New here? Go to [Get started](#get-started).
- Want to change or test the skills? Go to [Develop jiskills](#develop-jiskills).

## Get started

### 1. Install

**GitHub Copilot desktop app**

1. Click **Customize** in the sidebar.
2. Open the marketplace settings next to the marketplace dropdown and add the GitHub repository `jisiel/jiskills`.
3. Find **jiskills** on the **Browse** page and click **Install**.

These steps follow [GitHub's guide](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app). We have not tested them in the app yet.

**GitHub Copilot CLI**

```powershell
copilot plugin marketplace add jisiel/jiskills
copilot plugin install jiskills@jiskills
```

**Claude Code**

```powershell
claude plugin marketplace add jisiel/jiskills
claude plugin install jiskills@jiskills
```

Using Grok Build, formerly Cursor? See [other clients](docs/clients.md).

### 2. Give the agent a task

Open your project and describe what you want. In Copilot, write:

```text
Use the jiskills implement skill to let customers filter their orders by date.
```

In Claude Code:

```text
/jiskills:implement Let customers filter their orders by date
```

Include the name jiskills, because other plugins also have skills called `verify` and `review`.

### 3. What happens next

1. The agent reads your code and your project's own instructions.
2. It makes a short plan if the work has several parts, and starts without waiting for approval.
3. It builds and checks each part, then reviews the whole change.
4. It commits to a branch, never to your default branch, unless your project says not to commit. It never pushes, opens a pull request, or deploys unless you ask.
5. You get a short summary: the result, the choices it made, and anything it could not check.

The agent makes choices that are easy to change later, such as sort order or wording. It asks first when a mistake would be costly, for example deleting data, money, permissions, messages to real people, or production.

### The skills

| Skill | Use it when you want to |
|---|---|
| `implement` | get a whole task done |
| `plan` | see how a larger change could be split up, before any code is written |
| `verify` | check that a finished change works |
| `review` | have a change reviewed without anyone editing it |
| `retro` | learn from something that went wrong |

### When something goes wrong

Ask "what should we learn from this?" in the same conversation. In Claude Code you can also run `/jiskills:retro`. You get at most three suggestions, and nothing changes until you pick one. If one of these skills caused the problem, the suggestion can be a change to the skill itself.

### Good to know

- The tests so far are small and use one model. Try jiskills on a real but harmless task first.
- We have not tested whether the skills start on their own, so call them by name.

## Develop jiskills

Each skill is a Markdown file that the agent reads. All clients use the same files.

| Path | What it holds |
|---|---|
| `skills/<name>/SKILL.md` | The instructions for one skill |
| `references/communication.md` | How the agent reports back, shared by all skills |
| `AGENTS.md` | Instructions for agents that work on this repository |
| `plugin.json` and `.claude-plugin/` | Name, version, and marketplace details |
| `evals/` | Small test projects that show how an agent behaves with and without the skills |
| `scripts/` and `tests/` | The checker, its tests, and the test history |

### Change a skill

1. Create a branch. `main` only accepts pull requests.
2. Add a case to `evals/cases.py` that fails with the current text.
3. Edit the skill in this repository, not in an installed copy. Keep it short, because every word costs tokens each time the skill is used.
4. Run the checks below, then the behavior tests for the skill you changed.
5. Raise `version` in both `plugin.json` files. Otherwise people who have installed jiskills do not get the change.
6. Open a pull request that says what changed.

### Run the checks

You need Python 3.9 or later. These are free and take about a minute:

```powershell
python -B .\scripts\check_plugin.py
python -B -m unittest discover -s tests -p "test_*.py"
```

The behavior tests start real agent sessions and use your quota. [Testing the skills](docs/development.md) explains how to run them and read the results.

### Read more

- [Testing the skills](docs/development.md)
- [Other clients and local trials](docs/clients.md)
- [Test results](tests/trial-history.md)
- [Where the ideas come from](docs/sources.md): pstack by Lauren Tan and Michael Denyer, and the skills of Matt Pocock and Addy Osmani

[MIT License](LICENSE)
