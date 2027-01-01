# Change and test the skills

## Change a skill

1. Edit the skill in this repository. An installed skill is a copy that the next update overwrites.
2. Add a case to `evals/cases.py` that fails with the old text.
3. Change the text, and run the checks below.
4. Raise `version` in `plugin.json` and `.claude-plugin/plugin.json`. Claude Code keeps people on the version they have until this number changes.
5. Write down what you tested in the [test results](../tests/trial-history.md).

The `retro` skill can suggest the new wording and a test case when a skill has caused a mistake.

Keep the two manifests identical, except that only `plugin.json` has `$schema`.

## Run the checks

You need Python 3.9 or later. Run these in the plugin folder:

```powershell
python -B .\scripts\check_plugin.py
python -B -m unittest discover -s tests -p "test_*.py" -v
```

The first command checks the manifests, the skill headers, and the links between files. It also looks for a few kinds of secrets and internal paths, but it does not replace a real secret scanner. The second command tests that checker and the grading of the cases below. Neither starts a model.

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
- Compare two runs only if they used the same model, task, starting files, permissions, and rules for passing.
- Other plugins can affect a run. Check which skills and instructions the session has loaded.
- The cases are small. Before you rely on a changed skill, try it on a real but harmless task.
