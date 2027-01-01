"""Check this plugin's documented manifest subset and skill layout."""

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
NAME = re.compile(r"^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+[^)]*)?\)")
SKILLS = ("plan", "implement", "verify", "review", "retro")


def check(root):
    errors = []
    manifest_path = root / "plugin.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"Cannot read plugin.json: {exc}"]
    if not isinstance(manifest, dict):
        return ["plugin.json must contain an object"]
    allowed = {"$schema", "name", "version", "description", "license"}
    if set(manifest) - allowed:
        errors.append("plugin.json contains fields outside this checker's supported subset")
    if manifest.get("$schema") != SCHEMA:
        errors.append("plugin.json has an incorrect schema identifier")
    name = manifest.get("name")
    if not isinstance(name, str) or len(name) > 64 or not NAME.fullmatch(name):
        errors.append("plugin.json has an invalid name")
    for field in ("version", "description", "license"):
        if field in manifest and not isinstance(manifest[field], str):
            errors.append(f"plugin.json {field} must be a string")

    shipped = [manifest_path]
    claude_path = root / ".claude-plugin" / "plugin.json"
    try:
        claude_manifest = json.loads(claude_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"Cannot read .claude-plugin/plugin.json: {exc}")
    else:
        shipped.append(claude_path)
        shared = {key: value for key, value in manifest.items() if key != "$schema"}
        if claude_manifest != shared:
            errors.append(".claude-plugin/plugin.json must match plugin.json, without $schema")
    market_path = root / ".claude-plugin" / "marketplace.json"
    try:
        market = json.loads(market_path.read_text(encoding="utf-8"))
        entries = [(entry["name"], entry["source"]) for entry in market["plugins"]]
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
        errors.append(f"Cannot read .claude-plugin/marketplace.json: {exc}")
    else:
        shipped.append(market_path)
        if entries != [(name, "./")]:
            errors.append(".claude-plugin/marketplace.json must list only this plugin, with source ./")
    for skill_name in SKILLS:
        skill_dir = root / "skills" / skill_name
        skill_file = skill_dir / "SKILL.md"
        try:
            skill = skill_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"Cannot read skill {skill_name}: {exc}")
            continue
        frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", skill, re.DOTALL)
        if not frontmatter:
            errors.append(f"Skill frontmatter is missing: {skill_name}")
        else:
            fields = {}
            for line in frontmatter.group(1).splitlines():
                key, separator, value = line.partition(":")
                if not separator or key in fields:
                    errors.append(f"Skill frontmatter must contain unique scalar fields: {skill_name}")
                    continue
                fields[key] = value.strip()
            if fields.get("name") != skill_dir.name:
                errors.append(f"Skill name must match its directory: {skill_name}")
            if not fields.get("description"):
                errors.append(f"Skill description is missing: {skill_name}")
        shipped.extend(path for path in skill_dir.rglob("*") if path.is_file())
    for folder in ("references", "docs"):
        if (root / folder).is_dir():
            shipped.extend(path for path in (root / folder).rglob("*") if path.is_file())
    if (root / "AGENTS.md").is_file():
        shipped.append(root / "AGENTS.md")
    readme = root / "README.md"
    if readme.is_file():
        shipped.append(readme)
    else:
        errors.append("README.md is missing")

    sensitive_patterns = (
        re.compile(r"(?i)[a-z]:[\\/](?:development|users)[\\/]"),
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
    )
    for path in shipped:
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"Cannot read {path.relative_to(root)}: {exc}")
            continue
        if any(pattern.search(content) for pattern in sensitive_patterns):
            errors.append(f"Possible internal path or secret in {path.relative_to(root)}")
        if path.suffix.lower() != ".md":
            continue
        for target in LINK.findall(content):
            if re.match(r"^(?:https?://|mailto:|#)", target):
                continue
            relative = target.split("#", 1)[0]
            if not relative:
                continue
            resolved = (path.parent / relative).resolve()
            if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
                errors.append(f"Missing or external local reference in {path.relative_to(root)}: {target}")
    return errors


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else ROOT
    if len(sys.argv) > 2:
        sys.exit("Usage: python scripts/check_plugin.py [plugin-directory]")
    problems = check(root)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        sys.exit(1)
    print("Plugin subset and skill checks passed.")
