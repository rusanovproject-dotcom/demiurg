import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class HostEntryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.role = self.root / "ROLE.md"
        self.role.write_text("Укажи ID строки.")

    def wire(self, host, folder):
        return subprocess.run(
            ["bash", SCRIPTS / "wire-check.sh", "--host", host, folder, self.role],
            capture_output=True, text=True,
        )

    def link(self, host, folder):
        return subprocess.run(
            ["python3", SCRIPTS / "host-entry.py", "link", host, folder, self.role],
            capture_output=True, text=True,
        )

    def test_roles_share_changes_and_existing_identity_is_preserved(self):
        for host, name in [("codex", "AGENTS.md"), ("hermes", "SOUL.md")]:
            with self.subTest(host=host):
                project = self.root / host
                project.mkdir()
                entry = project / name
                self.assertNotEqual(self.wire(host, project).returncode, 0)
                self.assertEqual(self.link(host, project).returncode, 0)
                self.role.write_text(f"Итог с меткой {host}.")
                self.assertEqual(entry.read_text(), self.role.read_text())
                self.assertEqual(self.wire(host, project).returncode, 0)
                entry.unlink()
                entry.write_text("Действующая роль владельца.")
                self.assertNotEqual(self.wire(host, project).returncode, 0)
                self.assertNotEqual(self.link(host, project).returncode, 0)
                self.assertEqual(entry.read_text(), "Действующая роль владельца.")

    def test_matching_copy_is_not_a_shared_source(self):
        for host, name in [("codex", "AGENTS.md"), ("hermes", "SOUL.md")]:
            with self.subTest(host=host):
                (self.root / name).write_text(self.role.read_text())
                self.assertNotEqual(self.wire(host, self.root).returncode, 0)

    def test_empty_override_still_hides_project_role(self):
        self.assertEqual(self.link("codex", self.root).returncode, 0)
        for content in ["", "  "]:
            with self.subTest(content=content):
                override = self.root / "AGENTS.override.md"
                override.write_text(content)
                self.assertNotEqual(self.wire("codex", self.root).returncode, 0)
                self.assertNotEqual(self.link("codex", self.root).returncode, 0)
                self.assertEqual(override.read_text(), content)

    def test_project_override_changes_active_codex_identity(self):
        self.assertEqual(self.link("codex", self.root).returncode, 0)
        (self.root / "AGENTS.override.md").write_text("Роль соседнего проекта.")
        self.assertNotEqual(self.wire("codex", self.root).returncode, 0)


if __name__ == "__main__":
    unittest.main()
