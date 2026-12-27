#!/usr/bin/env python3
"""Compile files/cv.tex and check or refresh the committed PDF artifact."""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def pdf_text(path: Path) -> str:
    result = subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True, capture_output=True, text=True)
    return re.sub(r"\s+", " ", result.stdout).strip()


def is_tagged_pdf(path: Path) -> bool:
    result = subprocess.run(["pdfinfo", str(path)], check=True, capture_output=True, text=True)
    return re.search(r"^Tagged:\s+yes\s*$", result.stdout, flags=re.MULTILINE) is not None


class PdfAnchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = set()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            target = dict(attrs).get("href")
            if target:
                self.targets.add(target)


def check_pdf_structure(path: Path, tex: str) -> None:
    text = pdf_text(path)
    headings = [heading.replace(r"\&", "&") for heading in re.findall(r"\\section\{([^}]+)\}", tex)]
    positions = [text.find(heading) for heading in headings]
    if not headings or any(position < 0 for position in positions) or positions != sorted(positions):
        raise SystemExit("PDF text extraction does not preserve all CV section headings in source order")

    xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", str(path)], check=True, capture_output=True, text=True).stdout
    anchors = PdfAnchors()
    anchors.feed(xml)
    source_targets = set(re.findall(r"\\href\{\\detokenize\{([^}]+)\}\}", tex))
    missing = source_targets - anchors.targets
    if missing:
        raise SystemExit(f"Generated PDF is missing {len(missing)} hyperlink annotation(s) from files/cv.tex")


def check_application_cv(path: Path) -> None:
    info = subprocess.run(["pdfinfo", str(path)], check=True, capture_output=True, text=True).stdout
    if not re.search(r"^Pages:\s+1\s*$", info, re.MULTILINE):
        raise SystemExit("Application CV must be exactly one page")
    if not re.search(r"^Page size:\s+612 x 792 pts \(letter\)\s*$", info, re.MULTILINE):
        raise SystemExit("Application CV must use US Letter dimensions")
    if not is_tagged_pdf(path):
        raise SystemExit("Application CV PDF is not tagged")
    tex = (ROOT / "files/cv_application.tex").read_text(encoding="utf-8")
    check_pdf_structure(path, tex)
    text = pdf_text(path)
    forbidden = ("MATH 236:", "MATH 110:", "MATH H185:")
    if any(item in text for item in forbidden):
        raise SystemExit("Application CV includes hidden backend-only planned graduate coursework")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="replace files/cv.pdf with the freshly compiled PDF")
    parser.add_argument("--application", action="store_true", help="build and check the condensed application CV artifact")
    args = parser.parse_args()
    target = ROOT / ("files/cv_application.pdf" if args.application else "files/cv.pdf")
    source = ROOT / ("files/cv_application.tex" if args.application else "files/cv.tex")
    with tempfile.TemporaryDirectory(prefix="cv-build-") as temporary:
        temp = Path(temporary)
        for _ in range(2):
            result = subprocess.run([
                "pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                f"-output-directory={temp}", str(source),
            ], check=False, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if result.returncode:
                diagnostic = "\n".join(result.stdout.splitlines()[-45:])
                raise SystemExit(f"LaTeX compilation failed (exit {result.returncode}):\n{diagnostic}")
        generated = temp / source.with_suffix(".pdf").name
        if not generated.exists():
            raise SystemExit("LaTeX did not produce a PDF")
        if not is_tagged_pdf(generated):
            raise SystemExit("Generated CV PDF is not tagged")
        source_tex = source.read_text(encoding="utf-8")
        if args.application:
            check_application_cv(generated)
        else:
            check_pdf_structure(generated, source_tex)
        if args.write:
            shutil.copy2(generated, target)
            print(f"Recompiled {target.relative_to(ROOT)} from generated LaTeX.")
        else:
            if not target.exists():
                raise SystemExit("files/cv.pdf is missing; run python3 scripts/build_cv_pdf.py --write")
            if pdf_text(generated) != pdf_text(target):
                raise SystemExit("files/cv.pdf content is out of sync; run python3 scripts/build_cv_pdf.py --write")
            print("Compiled CV PDF content matches the committed artifact.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
