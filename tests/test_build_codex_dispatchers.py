"""Regression checks for Codex's instruction-only BALAI workflow pointers."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class BuildCodexDispatchersTests(unittest.TestCase):
    def test_cli_publishes_workflow_and_skill_pointers_in_project_only(self):
        with tempfile.TemporaryDirectory() as temporary_dir:
            temporary_root = Path(temporary_dir)
            project_root = temporary_root / "project"
            workflow_root = project_root / ".agent" / "workflows"
            workflow_root.mkdir(parents=True)
            (workflow_root / "git.md").write_text(
                "---\ndescription: Manage Git changes\n---\n\nCanonical workflow.\n",
                encoding="utf-8",
            )
            portable_skill = project_root / ".agent" / "skills" / "example" / "SKILL.md"
            portable_skill.parent.mkdir(parents=True)
            portable_skill.write_text(
                "---\nname: example\ndescription: Example portable skill\n---\n\nCanonical skill.\n",
                encoding="utf-8",
            )
            codex_home = temporary_root / "codex-home"
            script = Path(__file__).resolve().parents[1] / "scripts" / "build_codex_dispatchers.py"

            subprocess.run(
                [sys.executable, str(script), str(project_root)],
                env={**os.environ, "CODEX_HOME": str(codex_home), "PYTHONIOENCODING": "utf-8"},
                capture_output=True,
                check=True,
            )

            pointer_root = project_root / ".agents" / "skills"
            content = (pointer_root / "workflow-git" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(".agent/workflows/git.md", content)
            self.assertIn("nearest", content)
            self.assertIn("name: workflow-git", content)
            self.assertNotIn("resolve_workflow.py", content)
            self.assertNotIn("python ", content.lower())
            self.assertNotIn("Canonical workflow.", content)
            skill_pointer = (pointer_root / "example" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(".agent/skills/example/SKILL.md", skill_pointer)
            self.assertNotIn("Canonical skill.", skill_pointer)
            self.assertFalse(codex_home.exists())


if __name__ == "__main__":
    unittest.main()
