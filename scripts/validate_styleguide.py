#!/usr/bin/env python3
"""Ensure dev-only component fixtures build only with the styleguide overlay."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
MODE = sys.argv[1] if len(sys.argv) > 1 else "production"

if MODE == "production":
    site = ROOT / "_site"
    forbidden_path = site / "__dev" / "style-guide" / "index.html"
    if forbidden_path.exists():
        raise SystemExit("Development style guide leaked into production output")
    needles = ("Synthetic single entry", "Synthetic entry Alpha", "Synthetic Long Title")
    for path in site.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".html", ".xml", ".json", ".txt"}:
            text = path.read_text(errors="ignore")
            for needle in needles:
                if needle in text:
                    raise SystemExit(f"Development fixture {needle!r} found in {path.relative_to(site)}")
    print("Production output excludes development styleguide and synthetic academic fixtures.")
elif MODE == "showcase":
    page = ROOT / "_site-styleguide" / "__dev" / "style-guide" / "index.html"
    if not page.is_file():
        raise SystemExit("Styleguide overlay did not generate its showcase page")
    text = page.read_text(errors="ignore")
    for needle in ("Synthetic single entry", "Synthetic entry Alpha", "Synthetic Long Title", "Synthetic empty state", "Presentation Variants", "Page Structures and Mathematical Writing", "academic-pdf-embed"):
        if needle not in text:
            raise SystemExit(f"Styleguide showcase is missing expected sample: {needle}")
    print("Development styleguide renders all required synthetic content states.")
else:
    raise SystemExit("Usage: validate_styleguide.py [production|showcase]")
