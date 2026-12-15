#!/usr/bin/env python3
"""Protect owner-approved source PDFs from accidental replacement or omission."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def validate(root: Path) -> list[str]:
    manifest_path = root / "scripts/pdf-integrity.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"scripts/pdf-integrity.json is invalid or unavailable ({type(error).__name__})"]
    if manifest.get("algorithm") != "sha256" or not isinstance(manifest.get("files"), dict):
        return ["scripts/pdf-integrity.json must use sha256 and map source PDF paths to hashes"]
    errors = []
    expected = set(manifest["files"])
    generated = set(manifest.get("generated", ["cv.pdf"]))
    actual = {path.relative_to(root / "files").as_posix() for path in (root / "files").rglob("*.pdf") if path.relative_to(root / "files").as_posix() not in generated}
    for relative in sorted(expected - actual):
        errors.append(f"Missing owner-approved source PDF: files/{relative}")
    for relative in sorted(actual - expected):
        errors.append(f"Unreviewed source PDF added: files/{relative}")
    for relative, digest in manifest["files"].items():
        path = root / "files" / relative
        if path.is_file():
            actual_digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual_digest != digest:
                errors.append(f"Source PDF changed without an approved integrity update: files/{relative}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = validate(args.root)
    if errors:
        print("PDF integrity validation failed:\n" + "\n".join(f" - {error}" for error in errors))
        return 1
    print("Owner-approved source PDF integrity passed; generated cv.pdf is checked by the CV build pipeline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
