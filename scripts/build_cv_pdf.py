#!/usr/bin/env python3
"""Compile files/cv.tex and check or refresh the committed PDF artifact."""
from __future__ import annotations

import argparse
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="replace files/cv.pdf with the freshly compiled PDF")
    args = parser.parse_args()
    target = ROOT / "files/cv.pdf"
    with tempfile.TemporaryDirectory(prefix="cv-build-") as temporary:
        temp = Path(temporary)
        for _ in range(2):
            result = subprocess.run([
                "pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                f"-output-directory={temp}", str(ROOT / "files/cv.tex"),
            ], check=False, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if result.returncode:
                diagnostic = "\n".join(result.stdout.splitlines()[-45:])
                raise SystemExit(f"LaTeX compilation failed (exit {result.returncode}):\n{diagnostic}")
        generated = temp / "cv.pdf"
        if not generated.exists():
            raise SystemExit("LaTeX did not produce a PDF")
        if not is_tagged_pdf(generated):
            raise SystemExit("Generated CV PDF is not tagged")
        if args.write:
            shutil.copy2(generated, target)
            print("Recompiled files/cv.pdf from generated LaTeX.")
        else:
            if not target.exists():
                raise SystemExit("files/cv.pdf is missing; run python3 scripts/build_cv_pdf.py --write")
            if pdf_text(generated) != pdf_text(target):
                raise SystemExit("files/cv.pdf content is out of sync; run python3 scripts/build_cv_pdf.py --write")
            print("Compiled CV PDF content matches the committed artifact.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
