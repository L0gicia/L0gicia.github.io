#!/usr/bin/env python3
"""Check relative Markdown links in the current owner and maintenance guides."""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


OWNER_DOCUMENTS = (
    "README.md",
    "CONTENT_GUIDE.md",
    "docs/CHATGPT_HANDOFF.md",
    ".github/copilot-instructions.md",
    "docs/RECOVERY.md",
    "docs/SUSTAINABILITY.md",
    "docs/DESIGN_SYSTEM.md",
    "docs/HANDOFF.md",
    "docs/TASKS.md",
    "docs/plans/FUTURE_MAINTENANCE_HARDENING.md",
)
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)\s]+)(?:\s+[^)]*)?\)")


def validate_links(root: Path, documents: tuple[str, ...] = OWNER_DOCUMENTS) -> list[str]:
    root = root.resolve()
    errors = []
    for relative in documents:
        source = root / relative
        if not source.is_file():
            errors.append(f"{relative}: documentation file is missing")
            continue
        for target in LINK_PATTERN.findall(source.read_text(encoding="utf-8")):
            parsed = urlsplit(target.strip("<>"))
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = (source.parent / unquote(parsed.path)).resolve()
            try:
                destination.relative_to(root)
            except ValueError:
                errors.append(f"{relative}: relative link escapes the repository: {target}")
                continue
            if not destination.exists():
                errors.append(f"{relative}: relative link target does not exist: {target}")
    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = validate_links(root)
    if errors:
        print("Documentation link validation failed:\n" + "\n".join(f" - {error}" for error in errors))
        return 1
    print(f"Validated relative Markdown links in {len(OWNER_DOCUMENTS)} owner and maintenance documents.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
