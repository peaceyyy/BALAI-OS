"""Regression checks for Codex's instruction-only BALAI workflow pointers."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import build_codex_dispatchers


class BuildCodexDispatchersTests(unittest.TestCase):
    def test_generated_workflow_reads_exact_project_source_without_python(self):
        with tempfile.TemporaryDirectory() as temporary_dir:
            temporary_root = Path(temporary_dir)
            project_root = temporary_root / "project"
            workflow_root = project_root / ".agent" / "workflows"
            workflow_root.mkdir(parents=True)
            (workflow_root / "git.md").write_text(
                "---\ndescription: Manage Git changes\n---\n\nCanonical workflow.\n",
                encoding="utf-8",
            )
            skills_root = temporary_root / "codex-skills"

            with patch.object(build_codex_dispatchers, "codex_skills_root", return_value=skills_root):
                self.assertTrue(build_codex_dispatchers.build_codex_workflow_dispatchers(project_root))

            dispatcher_root = skills_root / "workflow-prompts"
            content = (dispatcher_root / "workflow-git" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(".agent/workflows/git.md", content)
            self.assertIn("nearest", content)
            self.assertIn("name: workflow-git", content)
            self.assertNotIn("resolve_workflow.py", content)
            self.assertNotIn("python ", content.lower())
            self.assertFalse((dispatcher_root / "_shared" / "resolve_workflow.py").exists())


if __name__ == "__main__":
    unittest.main()
