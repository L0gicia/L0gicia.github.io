from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.validate_styleguide import validate_production


class ProductionSafetyTests(unittest.TestCase):
    def test_empty_safe_output_passes(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "index.html").write_text("<html>Approved site content</html>")
            self.assertEqual([], validate_production(root))

    def test_private_tooling_fixture_and_synthetic_content_are_rejected(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs").mkdir()
            (root / "docs/draft.md").write_text("private draft")
            (root / "files").mkdir()
            (root / "files/synthetic-fixture.pdf").write_bytes(b"fixture")
            (root / "index.html").write_text("<html>Synthetic single entry</html>")
            errors = validate_production(root)
            self.assertTrue(any("tooling path leaked" in error for error in errors), errors)
            self.assertTrue(any("showcase text" in error for error in errors), errors)
            self.assertTrue(any("fixture asset path leaked" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
