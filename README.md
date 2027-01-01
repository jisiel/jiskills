# jiskills

Five skills that let a coding agent finish a task without much supervision. They are made for one person or a small team building fairly simple systems on a modest token budget. You describe the task. The agent plans if it needs to, builds, checks its work, and tells you what it decided along the way.

## Install

**Claude Code**

```powershell
claude plugin marketplace add jisiel/jiskills
claude plugin install jiskills@jiskills
```

**GitHub Copilot CLI**

```powershell
copilot plugin marketplace add jisiel/jiskills
copilot plugin install jiskills@jiskills
```

Using Grok Build, formerly Cursor? See [other clients](docs/clients.md).

## Start here

Open your project and give the agent a task. In Claude Code:

```text
/jiskills:implement Let customers filter their orders by date
```

In Copilot, write "Use the jiskills implement skill to..." and describe the task.

Use the full name. Other plugins also have skills called `verify` and `review`.

## What happens

1. The agent reads your code and your project's own instructions.
2. It makes a short plan if the work has several parts, and starts without waiting for approval.
3. It builds and checks each part, then reviews the whole change.
4. It commits to a separate branch. It never pushes, opens a pull request, or deploys unless you ask.
5. You get a short summary: the result, the choices it made, and anything it could not check.

The agent makes choices that are easy to change later, such as sort order or wording. It asks first when a mistake would be costly: deleting data, money, permissions, messages to real people, or production.

## The skills

| Skill | Use it when you want to |
|---|---|
| `implement` | get a whole task done |
| `plan` | see how a larger change could be split up, before any code is written |
| `verify` | check that a finished change works |
| `review` | have a change reviewed without anyone editing it |
| `retro` | learn from something that went wrong |

## When something goes wrong

Ask "what should we learn from this?" in the same conversation, or run `/jiskills:retro`. You get at most three suggestions, and nothing changes until you pick one. If one of these skills caused the problem, the suggestion can be a change to the skill itself.

## Good to know

- The tests so far are small and use one model. Try jiskills on a real but harmless task first.
- We have not tested whether the skills start on their own, so call them by name.

## More

- [Change and test the skills](docs/development.md)
- [Other clients and local trials](docs/clients.md)
- [Test results](tests/trial-history.md)
- [Where the ideas come from](docs/sources.md): pstack by Lauren Tan and Michael Denyer, and the skills of Matt Pocock and Addy Osmani

[MIT License](LICENSE)
