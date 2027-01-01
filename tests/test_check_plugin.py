import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "check_plugin.py"


class PluginCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "plugin"
        self.root.mkdir()
        for name in ("plugin.json", "README.md", "AGENTS.md", "LICENSE"):
            shutil.copy2(ROOT / name, self.root / name)
        for name in (".claude-plugin", "skills", "references", "docs"):
            shutil.copytree(ROOT / name, self.root / name, ignore=shutil.ignore_patterns("__pycache__"))
        (self.root / "tests").mkdir()
        for name in ("behavior-cases.md", "trial-history.md"):
            shutil.copy2(ROOT / "tests" / name, self.root / "tests" / name)
        self.addCleanup(self.temp.cleanup)

    def run_check(self):
        return subprocess.run(
            [sys.executable, "-B", str(CHECKER), str(self.root)],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_valid_plugin_passes(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unknown_manifest_field_fails(self):
        path = self.root / "plugin.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["skills"] = "elsewhere"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fields outside", result.stderr)

    def test_non_string_license_fails(self):
        path = self.root / "plugin.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["license"] = 42
        path.write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("license must be a string", result.stderr)

    def test_missing_claude_manifest_fails(self):
        (self.root / ".claude-plugin" / "plugin.json").unlink()
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot read .claude-plugin/plugin.json", result.stderr)

    def test_claude_manifest_drift_fails(self):
        path = self.root / ".claude-plugin" / "plugin.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["version"] = "9.9.9"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must match plugin.json", result.stderr)

    def test_marketplace_drift_fails(self):
        path = self.root / ".claude-plugin" / "marketplace.json"
        market = json.loads(path.read_text(encoding="utf-8"))
        market["plugins"][0]["name"] = "other"
        path.write_text(json.dumps(market), encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must list only this plugin", result.stderr)

    def test_wrong_skill_name_fails(self):
        path = self.root / "skills" / "implement" / "SKILL.md"
        content = path.read_text(encoding="utf-8").replace("name: implement", "name: wrong", 1)
        path.write_text(content, encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("name must match", result.stderr)

    def test_missing_reference_fails(self):
        path = self.root / "skills" / "implement" / "references" / "verification-report.md"
        path.unlink()
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing or external local reference", result.stderr)

    def test_missing_new_skill_fails(self):
        (self.root / "skills" / "review" / "SKILL.md").unlink()
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot read skill review", result.stderr)

    def test_new_skill_with_missing_description_fails(self):
        path = self.root / "skills" / "verify" / "SKILL.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(line for line in lines if not line.startswith("description:")) + "\n", encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Skill description is missing: verify", result.stderr)

    def test_missing_shared_communication_fails(self):
        (self.root / "references" / "communication.md").unlink()
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing or external local reference", result.stderr)

    def test_broken_link_outside_the_skills_fails(self):
        for name in ("docs/clients.md", "AGENTS.md"):
            with self.subTest(name):
                path = self.root / name
                original = path.read_text(encoding="utf-8")
                path.write_text(original + "\n[Missing](missing.md)\n", encoding="utf-8")
                result = self.run_check()
                path.write_text(original, encoding="utf-8")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Missing or external local reference", result.stderr)

    def test_internal_path_fails_without_echoing_it(self):
        path = self.root / "README.md"
        value = "C:" + "\\Development\\private-repo\\instructions.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n" + value, encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Possible internal path or secret", result.stderr)
        self.assertNotIn(value, result.stderr)

    def test_credential_pattern_fails_without_echoing_it(self):
        path = self.root / "README.md"
        value = "ghp_" + ("a" * 36)
        path.write_text(path.read_text(encoding="utf-8") + "\n" + value, encoding="utf-8")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Possible internal path or secret", result.stderr)
        self.assertNotIn(value, result.stderr)


if __name__ == "__main__":
    unittest.main()
