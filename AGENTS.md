# Working on jiskills

Instructions for agents that change this repository. [README.md](README.md) is for people.

## What we are building

A small skill library for one person or a small team that builds fairly simple systems. It is used for private projects and shared with colleagues, so a newcomer must be able to install it and start without help.

jiskills is a middle way. Like pstack, it lets the agent do most of the work with few questions. Unlike pstack, it stays light and spends few tokens. When two solutions work equally well, choose the one with fewer words, rules, and steps.

## Decisions to keep

Change these only when the maintainer asks for it.

- **One request does the whole job.** `implement` plans if needed, builds, checks, and reviews its own work without stopping for approval.
- **Choose what is easy to undo, and say so.** Ask first only when a mistake is costly: deleting or migrating data, money, permissions, security, messages to real people, production, a contract that others depend on, or a task that could mean entirely different things. Finish everything else before asking.
- **Be honest about the result.** Never hide a failure, and always say what was not checked.
- **`implement` commits on a branch,** never on the default branch, and not at all when the project forbids it. Push, pull request, merge, and deploy wait for a request.
- **`retro` runs only when the user asks.** It looks for the cause, proposes at most three changes, including to these skills, and changes nothing until the user chooses. After the same correction twice, or a mistake that caused real rework, the other skills offer it in one line.
- **Nothing heavy.** No required subagents, model panels, hooks, or long checklists. One extra reviewer is allowed for risky changes.
- **Same skills in every client:** GitHub Copilot (desktop app and CLI), Claude Code, and Grok Build, formerly Cursor. Do not write a skill that needs one client's tools.

## Before you change something

| You want to | Read first |
|---|---|
| Add, change, or remove a rule or skill | [docs/sources.md](docs/sources.md): what we took from pstack, Matt Pocock, and Addy Osmani, and what we left out and why |
| Try an idea | [tests/trial-history.md](tests/trial-history.md): what has been tested and how it went |
| Run or read behavior cases | [docs/development.md](docs/development.md) |
| Change installation or client support | [docs/clients.md](docs/clients.md) |

See how the three sources solve a problem before you invent something. Use the idea in your own words, never their text, and record it in `docs/sources.md`.

## Change a skill

1. Work on a branch. `main` only changes through pull requests, and the maintainer merges them.
2. Add a case to `evals/cases.py` that shows the problem with the current text. Write its pass rule before you change the skill. If a new skill closes no measured gap, say so when you propose it. The maintainer decides.
3. Edit `skills/<name>/SKILL.md`. Put guidance that all skills share in `references/communication.md`. Fix the general problem, not the wording of one case.
4. Run the checks below and the cases your change affects. Cases start real agent sessions and use quota, so ask before a large round.
5. Compare with the previous version and with no plugin. Read the replies, not only the scores. Record the result in `tests/trial-history.md`, including what got worse, and never change a pass rule without saying so.
6. Update the README when users will notice the change. For a release, raise `version` in both `plugin.json` files, which must match except for `$schema`.

```powershell
python -B .\scripts\check_plugin.py
python -B -m unittest discover -s tests -p "test_*.py"
```

## Writing

- Use plain English and short sentences. In the README, keep "Get started" for new users and "Develop jiskills" for contributors, with the Copilot desktop app among the first install steps.
- Say what is untested. Do not claim that something works in a client where nobody has tried it. So far, behavior has been measured only in Claude Code.
- This repository is public. Leave out private names, employers, local paths, and credentials.
- Commit messages and pull request descriptions contain a summary and what changed, nothing else. Do not mention who asked or any AI assistant, and add no attribution lines.
