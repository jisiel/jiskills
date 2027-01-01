# Testing the skills

The [README](../README.md#develop-jiskills) describes how to change a skill and run the quick checks. This page covers what those checks look at, how to test an agent's behavior, and how to read the results.

## What the quick checks cover

`check_plugin.py` checks the manifests, the skill headers, and the links between files. It also looks for a few kinds of secrets and internal paths, but it does not replace a real secret scanner. The unit tests cover that checker and the grading of the cases below. Neither starts a model.

Keep `plugin.json` and `.claude-plugin/plugin.json` identical, except that only the first has `$schema`. The checker stops you if they differ.

## Test how an agent behaves

The [behavior cases](../tests/behavior-cases.md) describe what good work looks like. `evals/cases.py` holds 26 small projects, most of them based on those cases. `evals/run.py` gives each one to an agent and grades the result:

```powershell
python -B .\evals\run.py run --out $env:TEMP\projects-a1 --arms plain,auto,named --runs 2
python -B .\evals\run.py report $env:TEMP\projects-a1
```

This starts real model sessions on your account, and Claude Code must be signed in for terminal use.

| Arm | What the agent gets |
|---|---|
| `plain` | No plugin |
| `auto` | The plugin, but no skill is named |
| `named` | The plugin and the matching skill; cases that no skill covers are left out |

To run the sessions another way, use `run.py prepare` to create the projects and `run.py grade` to check the results.

## Read the results

- Read the answers as well as the score. The checks of the answers are simple text patterns. In the two planning cases, they show only that each topic is mentioned.
- Write the case and its pass rule before you change the skill. If a rule has to change later, say so in the test results, because older scores can no longer be compared.
- Run each case at least twice. One run can pass or fail by chance.
- Compare two runs only if they used the same model, task, starting files, permissions, and rules for passing.
- Other plugins can affect a run. Check which skills and instructions the session has loaded.
- The cases are small. Before you rely on a changed skill, try it on a real but harmless task.
- Write down what you tested in the [test results](../tests/trial-history.md), including what failed.
