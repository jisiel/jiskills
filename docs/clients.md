# Other clients and local trials

To install from GitHub in Claude Code or Copilot CLI, follow the [README](../README.md#install). That was tested with version 0.4.0 on January 1, 2027. This page covers the other clients, and how to try a local copy without installing it.

## Which file each client reads

All clients load the same `skills` folder. Only the manifest differs:

| Client | Manifest |
|---|---|
| GitHub Copilot CLI | `plugin.json`, from [Agent Plugins 1.0](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating) |
| Claude Code | [`.claude-plugin/plugin.json`](https://code.claude.com/docs/en/plugins/manifest-reference) |
| Grok Build desktop app, formerly Cursor | `plugin.json`, as an [Agent Plugin](https://docs.grok.com/build/agents-window/reference/plugins) |
| Grok Build terminal (`grok`) | Either one |

## When two plugins use the same name

Other plugins can have skills with the same names, and each client chooses between them in its own way. Include `jiskills` when you call a skill, and check which one the client loads.

## Try a local copy

The `--plugin-dir` flag loads a folder for one session and installs nothing.

**Claude Code.** Check the plugin from its own folder:

```powershell
claude plugin validate .
claude --plugin-dir . plugin details jiskills
```

The second command should list five skills. You can ignore the warning about a missing author and icon.

Then open your project and run `claude --plugin-dir` followed by the full path to the plugin folder. Put the path in quotes if it contains spaces. After changing a plugin file, run `/reload-plugins`.

**Copilot CLI.** Check the plugin from its own folder:

```powershell
copilot --plugin-dir .
```

Run `/skills list` in the session and look for the five skills from `jiskills`. Then open your project and run `copilot --plugin-dir` followed by the full path to the plugin folder. After changing a plugin file, restart the CLI.

## Copilot app

The app can [add a marketplace and install its plugins](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) under **Customize**. This repository is a marketplace, but we have not tested it in the app.

## Grok Build

Cursor was [renamed Grok Build](https://grokmag.com/news/cursor-is-now-grok-build/) on November 30, 2026. The desktop app and the `grok` terminal client load local plugins from different places, so set up each one you use. Start by downloading or cloning this repository, and run the commands in its folder.

**Terminal**

```powershell
grok plugin validate .
grok plugin install . --trust
grok inspect
```

`grok inspect` should list five skills with `plugin: jiskills`. The installation copies the whole folder for your user account. After changing a file, run `grok plugin uninstall jiskills --confirm` and install again. Call a skill with its full name, such as `/jiskills:review`.

**Desktop app**

The app loads local plugins from `.cursor\plugins\local` in your home folder. It [skips links that point elsewhere](https://docs.grok.com/build/agents-window/plugins), so copy the files:

```powershell
$target = Join-Path $HOME ".cursor\plugins\local\jiskills"
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item plugin.json, LICENSE, README.md, .claude-plugin, docs, references, skills $target -Recurse -Force
```

Restart the app or run **Developer: Reload Window**. The five skills should appear under **Customize**. Call one in chat with a slash and its name, such as `/implement`. Copy the files again after each change. In a company account, an administrator may need to allow local plugins.
