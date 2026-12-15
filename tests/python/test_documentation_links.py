import tempfile
import unittest
from pathlib import Path

from scripts.validate_documentation import validate_links


class DocumentationLinkTests(unittest.TestCase):
    def test_relative_files_directories_and_external_links_are_accepted(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs").mkdir()
            (root / "docs/guide.md").write_text(
                "[A file](../README.md) [A directory](./) [External](https://example.test/path) [Anchor](#part)\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("Owner guide\n", encoding="utf-8")
            self.assertEqual(validate_links(root, ("docs/guide.md",)), [])

    def test_missing_and_repository_escaping_targets_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repository"
            root.mkdir()
            (root / "guide.md").write_text(
                "[Missing](absent.md) [Outside](../../outside.md)\n", encoding="utf-8")
            errors = validate_links(root, ("guide.md",))
            self.assertTrue(any("does not exist" in error and "absent.md" in error for error in errors), errors)
            self.assertTrue(any("escapes the repository" in error and "outside.md" in error for error in errors), errors)

    def test_owner_and_maintenance_documents_link_to_real_files(self):
        repository = Path(__file__).resolve().parents[2]
        self.assertEqual(validate_links(repository), [])


if __name__ == "__main__":
    unittest.main()
