#!/usr/bin/env python3
"""Require full immutable commit pins for third-party GitHub Actions."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
USE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)(?:\s+#\s*(.+))?\s*$", re.M)
SHA = re.compile(r"[0-9a-f]{40}")


def validate(root: Path) -> list[str]:
    errors = []
    for workflow in sorted((root / ".github/workflows").glob("*.yml")):
        for line_number, line in enumerate(workflow.read_text(encoding="utf-8").splitlines(), 1):
            if not re.search(r"\buses:\s*", line):
                continue
            match = USE.match(line)
            if not match:
                errors.append(f"{workflow.relative_to(root)}:{line_number}: malformed uses reference")
                continue
            reference, version = match.groups()
            if "@" not in reference or not SHA.fullmatch(reference.rsplit("@", 1)[1]):
                errors.append(f"{workflow.relative_to(root)}:{line_number}: action must be pinned to a full lowercase commit SHA")
            if not version:
                errors.append(f"{workflow.relative_to(root)}:{line_number}: add a human-readable upstream version comment")
    return errors


if __name__ == "__main__":
    problems = validate(ROOT)
    if problems:
        print("Workflow action pin validation failed:\n" + "\n".join(f" - {item}" for item in problems), file=sys.stderr)
        raise SystemExit(1)
    print("All third-party workflow actions use full SHA pins with upstream version comments.")
