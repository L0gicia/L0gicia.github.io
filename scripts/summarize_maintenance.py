#!/usr/bin/env python3
"""Summarize monthly advisory tool outcomes without hiding unavailable checks."""
import argparse
import json
from pathlib import Path


def exit_code(directory: Path, name: str) -> int | None:
    try:
        return int((directory / f"{name}.exit-code").read_text().strip())
    except (OSError, ValueError):
        return None


def summarize(directory: Path) -> list[str]:
    lines = ["## Maintenance tool outcomes", ""]
    content_code = exit_code(directory, "content")
    lines.append("- Content and canonical metadata validation: " + ("passed." if content_code == 0 else f"failed (exit {content_code}); inspect `content.txt`." if content_code is not None else "incomplete; no exit status was recorded."))

    audit_path = directory / "npm-audit.json"
    try:
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        counts = audit["metadata"]["vulnerabilities"]
        detail = ", ".join(f"{counts.get(level, 0)} {level}" for level in ("critical", "high", "moderate", "low", "info"))
        lines.append(f"- npm audit: completed; {detail} findings (a nonzero CLI status can mean findings, not tool failure). See `npm-audit.json`.")
    except (OSError, ValueError, KeyError, TypeError):
        lines.append("- npm audit: incomplete/unavailable; no valid JSON vulnerability summary. See `npm-audit.json`.")

    for name, label, shape in (
        ("npm-outdated", "npm outdated", dict),
        ("python-outdated", "Python outdated packages", list),
    ):
        try:
            value = json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))
            if not isinstance(value, shape):
                raise ValueError("unexpected report shape")
            amount = len(value)
            lines.append(f"- {label}: completed; {amount} outdated package entries reported. Outdated does not mean vulnerable.")
        except (OSError, ValueError):
            lines.append(f"- {label}: incomplete/unavailable; inspect `{name}.json`.")

    bundle_code = exit_code(directory, "bundler-outdated")
    if bundle_code == 0 and (directory / "bundler-outdated.txt").is_file():
        lines.append("- Bundler outdated-gem check: completed; see `bundler-outdated.txt` for the resolved/latest comparison.")
    else:
        lines.append(f"- Bundler outdated-gem check: incomplete/unavailable (exit {bundle_code}); inspect `bundler-outdated.txt`.")

    advisory_code = exit_code(directory, "external-advisory")
    report_path = directory / "maintenance-report.md"
    if advisory_code == 0 and report_path.is_file():
        lines.append("- Academic term/profile and bounded external-link advisory: completed; see `maintenance-report.md` for findings, inconclusive results and skipped links.")
    else:
        lines.append(f"- Academic term/profile and external-link advisory: incomplete/unavailable (exit {advisory_code}).")
    lines.extend(["- Deprecation notices are not exhaustively enumerated by these version/advisory tools; check provider notices and update changelogs during human review.", "", "Outdated packages are not vulnerability findings. External URL failures are advisory and require confirmation. No report changes academic facts or dependencies."])
    return lines


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, default=Path("maintenance-artifacts"))
    args = parser.parse_args()
    lines = summarize(args.directory)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
