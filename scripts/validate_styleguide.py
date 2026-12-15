#!/usr/bin/env python3
"""Keep development fixtures and repository tooling out of production output."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_PATHS = (
    "__dev", "tests", "scripts", "docs", ".github", "_styleguide", "_drafts", "maintenance-artifacts",
    ".artifacts", "local", "node_modules", "vendor", "__pycache__",
)
FORBIDDEN_FILES = (
    "README.md", "AGENTS.md", "CONTENT_GUIDE.md", "package.json", "package-lock.json",
    "Gemfile", "Gemfile.lock", "requirements-cv.txt", "playwright.config.js",
    "playwright.deployment.config.js", "playwright.visual.config.js", "site-manifest.json",
)
FORBIDDEN_FILE_PREFIXES = ("files/synthetic-", "files/synthetic/")
FIXTURE_TEXT = (
    "Synthetic single entry", "Synthetic entry Alpha", "Synthetic Long Title",
    "Synthetic minimal metadata", "Synthetic many-record entry",
    "Synthetic Future Course", "Synthetic Future Talk", "Synthetic Teaching Role",
    "Synthetic Research Growth Scenario", "Synthetic Evolving Work", "FUTURE 501A",
)


def validate_production(site: Path) -> list[str]:
    errors = []
    if not site.is_dir():
        return ["Production output directory is missing"]
    for relative in FORBIDDEN_PATHS:
        if (site / relative).exists():
            errors.append(f"Development/private tooling path leaked into production output: {relative}")
    for relative in FORBIDDEN_FILES:
        if (site / relative).exists():
            errors.append(f"Development/private tooling file leaked into production output: {relative}")
    for prefix in FORBIDDEN_FILE_PREFIXES:
        if any(path.is_file() and path.relative_to(site).as_posix().startswith(prefix) for path in site.rglob("*")):
            errors.append(f"Synthetic fixture asset path leaked into production output: {prefix}")
    for path in site.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".html", ".xml", ".json", ".txt", ".md"}:
            text = path.read_text(errors="ignore")
            for needle in FIXTURE_TEXT:
                if needle in text:
                    errors.append(f"Development showcase text {needle!r} leaked into {path.relative_to(site)}")
    return errors


def validate_showcase(site: Path) -> list[str]:
    page = site / "__dev/style-guide/index.html"
    if not page.is_file():
        return ["Styleguide overlay did not generate its showcase page"]
    text = page.read_text(errors="ignore")
    expected = ("Synthetic single entry", "Synthetic entry Alpha", "Synthetic Long Title", "Synthetic minimal metadata", "Synthetic many-record entry 08", "Synthetic empty state", "Presentation Variants", "Page Structures and Mathematical Writing", "academic-pdf-embed")
    return [f"Development showcase is missing expected sample: {needle}" for needle in expected if needle not in text]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("production", "showcase"), nargs="?", default="production")
    parser.add_argument("--site", type=Path, help="site directory to inspect")
    args = parser.parse_args()
    default = ROOT / ("_site-styleguide" if args.mode == "showcase" else "_site")
    errors = validate_showcase(args.site or default) if args.mode == "showcase" else validate_production(args.site or default)
    if errors:
        print("Site fixture exclusion failed:\n" + "\n".join(f" - {error}" for error in errors), file=sys.stderr)
        return 1
    print("Development showcase renders required synthetic states." if args.mode == "showcase" else "Production output excludes development fixtures, repository tooling, and private/documentation paths.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
