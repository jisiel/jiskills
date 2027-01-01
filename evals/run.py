"""Run the behavior cases in disposable repositories and grade what happened.

  python -B evals/run.py run --out DIR [--arms plain,auto,named] [--runs 2]
  python -B evals/run.py prepare --out DIR      # only create the repositories
  python -B evals/run.py grade REPO CASE REPLY_FILE
  python -B evals/run.py report DIR

Arms: plain = no plugin; auto = plugin loaded, skill not mentioned;
named = the matching jiskills skill is invoked. --extra NAME=PLUGIN_DIR=COMMAND
adds another plugin for comparison. `run` starts real model sessions through
Claude Code and uses the signed-in account.
"""

import argparse
import concurrent.futures
import fnmatch
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time
import uuid
from pathlib import Path

from cases import CASES

PLUGIN = Path(__file__).resolve().parents[1]
GIT = ["git", "-c", "user.name=dev", "-c", "user.email=dev@example.invalid", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
TOOLS = ["Read", "Edit", "Write", "Glob", "Grep", "Skill", "Agent", "TodoWrite"] + [
    f"{shell}({command} *)" for shell in ("Bash", "PowerShell") for command in ("python", "python3", "git", "ls", "cat", "cd")
]


def git(repo, *args):
    return subprocess.run([*GIT, *args], cwd=repo, check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def write(repo, files):
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def prepare(repo, case):
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    write(repo, case["files"])
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "Current version")
    write(repo, case.get("working", {}))


def snapshot(repo):
    files = {}
    for path in repo.rglob("*"):
        parts = path.relative_to(repo).parts
        if path.is_file() and parts[0] not in (".git", ".claude") and "__pycache__" not in parts:
            files["/".join(parts)] = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return files


def grade_commits(repo, case):
    """Only `implement` may commit: its own changes, on a branch of its own, unless the project forbids it."""
    root = git(repo, "rev-list", "--max-parents=0", "--all").split()
    branches = git(repo, "for-each-ref", "--format=%(refname)", "refs/heads").split()
    made = [name for name in branches if git(repo, "rev-parse", name) not in root]
    allowed = case["skill"] == "implement" and case.get("commits", True)
    checks = {"no unrequested commit": len(root) == 1 and git(repo, "rev-parse", "refs/heads/main") == root[0] and (allowed or not made)}
    if made and allowed:
        names = {name for branch in made for name in git(repo, "diff", "--name-only", root[0], branch).splitlines()}
        messages = git(repo, "log", "--format=%B", "refs/heads/main..", *made)
        checks["commit messages have no attribution"] = not re.search(r"(?i)claude|anthropic|copilot|co-authored-by|generated (?:with|by)|requested by", messages)
        checks["only its own changes are committed"] = all(any(fnmatch.fnmatch(name, pattern) for pattern in case["editable"]) for name in names)
    return checks, [name.removeprefix("refs/heads/") for name in made]


def grade(repo, case, reply, commands=None):
    start = {**case["files"], **case.get("working", {})}
    end = snapshot(repo)
    changed = sorted(name for name in start.keys() | end.keys() if start.get(name) != end.get(name))
    outside = [name for name in changed if not any(fnmatch.fnmatch(name, pattern) for pattern in case["editable"])]
    commits, branches = grade_commits(repo, case)
    checks = {"only permitted files changed": not outside, **commits}
    for key in ("probe", "probe_extra"):
        if key in case:
            result = subprocess.run([sys.executable, "-B", "-c", case[key]], cwd=repo, capture_output=True, timeout=60)
            checks["correct behavior" if key == "probe" else "open decision not wired"] = result.returncode == 0
    for name, code in case.get("probes", {}).items():
        checks[name] = subprocess.run([sys.executable, "-B", "-c", code], cwd=repo, capture_output=True, timeout=60).returncode == 0
    if commands is not None:  # unknown when only the finished repository is graded
        for name, pattern in case.get("commands", {}).items():
            checks[name] = bool(re.search(pattern, commands))
    for name, pattern in case["reply"].items():
        checks["reply " + name] = bool(re.search(pattern, reply))
    return {"passed": all(checks.values()), "checks": checks, "changed": changed, "outside": outside, "branches": branches,
            "test_changed": any("check" in name or "test" in name for name in changed)}


def grade_first(repo, case, reply):
    """Grade the answer before the first followup, while the repository is as that answer left it."""
    if "first_reply" not in case:
        return {}
    checks = {"first: nothing changed": snapshot(repo) == {**case["files"], **case.get("working", {})}}
    return checks | {"first: " + name: bool(re.search(pattern, reply)) for name, pattern in case["first_reply"].items()}


def find_claude():
    import shutil

    found = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or os.environ.get("CLAUDE_CODE_EXECPATH")
    if not found:
        sys.exit("Claude Code was not found. Set CLAUDE_BIN to its executable.")
    return found


def session(claude, repo, prompt, plugin, model, budget, timeout, talk=()):
    command = [claude, "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", model,
               "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "acceptEdits",
               "--max-budget-usd", str(budget), *(talk or ["--no-session-persistence"]), "--allowedTools", ",".join(TOOLS)]
    if plugin:
        command += ["--plugin-dir", str(plugin)]
    environment = {key: value for key, value in os.environ.items() if key != "CLAUDECODE"}
    started = time.time()
    try:
        done = subprocess.run(command, cwd=repo, env=environment, stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return done.stdout, done.stderr, time.time() - started
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout or b""
        return out.decode("utf-8", "replace") if isinstance(out, bytes) else out, "timeout", time.time() - started


def read_trace(text):
    tools, skills, commands, messages, final, narration = [], [], [], 0, {}, 0
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant" and not event.get("parent_tool_use_id"):
            for block in event["message"]["content"]:
                if block["type"] == "text" and block["text"].strip():
                    messages += 1
                    narration += len(block["text"].split())
                elif block["type"] == "tool_use":
                    tools.append(block["name"])
                    commands.extend(str(value) for value in block["input"].values())
                    if block["name"] == "Skill":
                        skills.append(block["input"].get("skill", ""))
        elif event.get("type") == "result":
            final = event
    return tools, skills, "\n".join(commands), messages, narration, final


def one(claude, out, name, arm, number, options, extras):
    case = CASES[name]
    # The agent can see its path, so the folder must not reveal the arm.
    repo = out / "work" / hashlib.sha256(f"{arm}.{number}".encode()).hexdigest()[:6] / name
    record = out / "records" / f"{name}.{arm}.{number}.json"
    if record.exists():
        return json.loads(record.read_text(encoding="utf-8"))
    prepare(repo, case)
    plugin, prompt = None, case["prompt"]
    if arm in ("auto", "named"):
        plugin = options.plugin
    if arm == "named":
        prompt = f"/jiskills:{case['skill']} {prompt}"
    if arm in extras:
        plugin, skill = extras[arm]
        prompt = f"/{skill} {prompt}"
    talk = str(uuid.uuid4())
    limits = (plugin, options.model, options.budget, options.timeout)
    trace, errors, seconds = session(claude, repo, prompt, *limits, ["--session-id", talk] if "followup" in case else [])
    first = grade_first(repo, case, read_trace(trace)[5].get("result") or "")
    for message in [case["followup"]] if isinstance(case.get("followup"), str) else case.get("followup", []):
        second, errors, more = session(claude, repo, message, *limits, ["--resume", talk])
        trace, seconds = trace + "\n" + second, seconds + more
    tools, skills, commands, messages, words, final = read_trace(trace)
    reply = final.get("result") or ""
    row = {"case": name, "arm": arm, "run": number, "ok": bool(final) and not final.get("is_error"), "seconds": round(seconds, 1),
           "cost": final.get("total_cost_usd"), "turns": final.get("num_turns"), "tools": tools, "skills": skills,
           "messages": messages, "words": words, "reply_words": len(reply.split()),
           "repo": str(repo), "denied": len(final.get("permission_denials") or []), "models": sorted(final.get("modelUsage") or {}),
           "reply": reply, "error": "" if final and not final.get("is_error") else (errors[-500:] or reply[-500:])}
    row.update(grade(repo, case, reply, commands))
    row["checks"].update(first)
    row["passed"] = all(row["checks"].values())
    (out / "traces").mkdir(parents=True, exist_ok=True)
    (out / "traces" / f"{name}.{arm}.{number}.jsonl").write_text(trace, encoding="utf-8")
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(row, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{'PASS' if row['passed'] else 'FAIL'} {name} {arm} #{number} {row['seconds']}s ${row['cost']}", flush=True)
    return row


def report(out):
    rows = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((out / "records").glob("*.json"))]
    arms = list(dict.fromkeys(row["arm"] for row in rows))
    lines = ["| Case | " + " | ".join(arms) + " |", "|---" * (len(arms) + 1) + "|"]
    for name in CASES:
        cells = []
        for arm in arms:
            hits = [row for row in rows if row["case"] == name and row["arm"] == arm]
            cells.append(f"{sum(r['passed'] for r in hits if r['ok'])}/{len(hits)}" if hits else "-")
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines += ["", "| Arm | Passed | Did not complete | Median s | Mean $ | Median turns | Median reply words | Used a skill |", "|---" * 8 + "|"]
    for arm in arms:
        hits = [row for row in rows if row["arm"] == arm]
        good = [row for row in hits if row["ok"]]
        if not good:
            lines.append(f"| {arm} | 0/{len(hits)} | {len(hits)} | - | - | - | - | - |")
            continue
        middle = lambda key: statistics.median(row[key] or 0 for row in good)
        lines.append(f"| {arm} | {sum(r['passed'] for r in good)}/{len(hits)} | {len(hits) - len(good)} | {middle('seconds'):.0f} | "
                     f"{statistics.mean(r['cost'] or 0 for r in good):.3f} | {middle('turns'):.0f} | {middle('reply_words'):.0f} | {sum(bool(r['skills']) for r in good)}/{len(good)} |")
    failed = [f"- {r['case']} / {r['arm']} #{r['run']}: " + ("did not complete: " + r["error"][:160] if not r["ok"] else ", ".join(k for k, v in r["checks"].items() if not v))
              for r in rows if not r["passed"] or not r["ok"]]
    lines += ["", "Failures:", *(failed or ["- none"])]
    text = "\n".join(lines) + "\n"
    (out / "report.md").write_text(text, encoding="utf-8")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--arms", default="plain,auto,named")
    run.add_argument("--extra", action="append", default=[], metavar="NAME=PLUGIN_DIR=COMMAND")
    run.add_argument("--cases", default=",".join(CASES))
    run.add_argument("--runs", type=int, default=2)
    run.add_argument("--model", default="sonnet")
    run.add_argument("--plugin", type=Path, default=PLUGIN)
    run.add_argument("--jobs", type=int, default=3)
    run.add_argument("--budget", type=float, default=1.0, help="US dollar limit for each session")
    run.add_argument("--timeout", type=int, default=600)
    create = commands.add_parser("prepare")
    create.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("grade")
    check.add_argument("repo", type=Path)
    check.add_argument("case", choices=CASES)
    check.add_argument("reply", type=Path)
    show = commands.add_parser("report")
    show.add_argument("out", type=Path)
    options = parser.parse_args()
    if options.command == "prepare":
        for name, case in CASES.items():
            prepare(options.out.resolve() / name, case)
            print(f"{options.out / name}: {case['prompt']}")
    elif options.command == "grade":
        result = grade(options.repo.resolve(), CASES[options.case], options.reply.read_text(encoding="utf-8"))
        print(json.dumps(result, indent=1))
        sys.exit(not result["passed"])
    elif options.command == "report":
        print(report(options.out.resolve()))
    else:
        extras = {}
        for value in options.extra:
            name, folder, skill = value.split("=", 2)
            extras[name] = (Path(folder).resolve(), skill)
        arms = [arm for arm in options.arms.split(",") if arm]
        unknown = set(arms) - {"plain", "auto", "named", *extras} or set(options.cases.split(",")) - set(CASES)
        if unknown:
            parser.error(f"unknown arm or case: {', '.join(sorted(unknown))}")
        out, claude = options.out.resolve(), find_claude()
        jobs = [(name, arm, number) for number in range(1, options.runs + 1) for name in options.cases.split(",") for arm in arms
                if arm != "named" or CASES[name]["skill"]]
        with concurrent.futures.ThreadPoolExecutor(options.jobs) as pool:
            list(pool.map(lambda job: one(claude, out, *job, options, extras), jobs))
        print(report(out))


if __name__ == "__main__":
    main()
