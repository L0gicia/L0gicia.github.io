import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.validate_pdf_integrity import validate


class PdfIntegrityTests(unittest.TestCase):
    def make_root(self):
        temporary = TemporaryDirectory()
        root = Path(temporary.name)
        (root / "files").mkdir()
        (root / "scripts").mkdir()
        return temporary, root

    def test_approved_source_pdf_and_generated_cv_are_allowed(self):
        temporary, root = self.make_root()
        self.addCleanup(temporary.cleanup)
        source = root / "files/source.pdf"
        source.write_bytes(b"approved")
        (root / "files/cv.pdf").write_bytes(b"generated")
        manifest = {"algorithm": "sha256", "files": {"source.pdf": hashlib.sha256(b"approved").hexdigest()}, "generated": ["cv.pdf"]}
        (root / "scripts/pdf-integrity.json").write_text(json.dumps(manifest))
        self.assertEqual([], validate(root))

    def test_replacement_omission_and_unreviewed_pdf_fail(self):
        temporary, root = self.make_root()
        self.addCleanup(temporary.cleanup)
        (root / "files/source.pdf").write_bytes(b"changed")
        (root / "files/unreviewed.pdf").write_bytes(b"new")
        manifest = {"algorithm": "sha256", "files": {"source.pdf": hashlib.sha256(b"approved").hexdigest()}, "generated": ["cv.pdf"]}
        (root / "scripts/pdf-integrity.json").write_text(json.dumps(manifest))
        errors = validate(root)
        self.assertTrue(any("changed without" in error for error in errors))
        self.assertTrue(any("Unreviewed source PDF" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
