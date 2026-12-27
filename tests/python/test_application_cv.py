from __future__ import annotations

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import generate_cv  # noqa: E402


class ApplicationCvTests(unittest.TestCase):
    def test_source_is_deterministic_and_excludes_planned_course_records(self):
        academic = generate_cv.read_yaml(ROOT / "_data/academic.yml")
        config = generate_cv.read_yaml(ROOT / "_config.yml")
        coursework = generate_cv.read_yaml(ROOT / "_data/coursework.yml")
        source = generate_cv.render_application_cv(
            academic, config, coursework, generate_cv.read_collection("_portfolio"), generate_cv.read_collection("_teaching")
        )
        assert source == (ROOT / "files/cv.tex").read_text(encoding="utf-8")
        assert "MATH 236" not in source and "MATH 110" not in source and "MATH H185" not in source
        assert "The Collatz Conjecture and Non Trivial Cycles" in source
        assert "Decompositions of $V_n \\otimes V_m$" in source
    
    
    def test_pdf_is_single_letter_page_with_links_and_math(self):
        for tool in ("pdfinfo", "pdftotext", "pdftohtml"):
            if subprocess.run(["sh", "-c", f"command -v {tool}"], capture_output=True).returncode != 0:
                self.skipTest("Poppler tools are installed by the later CV validation stage")
        pdf = ROOT / "files/cv.pdf"
        info = subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True, text=True).stdout
        assert re.search(r"^Pages:\s+1\s*$", info, re.MULTILINE)
        assert re.search(r"^Page size:\s+612 x 792 pts \(letter\)\s*$", info, re.MULTILINE)
        text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True, capture_output=True, text=True).stdout
        assert "Vn ⊗ Vm" in text and "sl(2, C)" in text
        xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(pdf)], check=True, capture_output=True, text=True).stdout
        links = re.findall(r'<a href="([^"]+)"', xml)
        source = (ROOT / "files/cv.tex").read_text(encoding="utf-8")
        expected = set(re.findall(r"\\href\{\\detokenize\{([^}]+)\}\}", source))
        assert expected and expected.issubset(set(links))

    def test_every_public_cv_download_targets_the_generated_artifact(self):
        for page in ("_pages/cv.md", "_pages/about.md"):
            source = (ROOT / page).read_text(encoding="utf-8")
            assert "{{ '/files/cv.pdf' | relative_url }}" in source
        assert (ROOT / "files/cv.pdf").is_file()
