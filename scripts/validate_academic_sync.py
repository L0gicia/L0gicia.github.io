#!/usr/bin/env python3
"""Validate shared academic records and their selection metadata."""
from __future__ import annotations

import re
from pathlib import Path

import yaml
from validate_content_schema import load_yaml

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def load(path: Path):
    try:
        return load_yaml(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        ERRORS.append(f"{path.relative_to(ROOT)}: {error}")
        return None


def records(directory: str) -> list[tuple[Path, dict]]:
    results = []
    for path in sorted((ROOT / directory).glob("*.md")):
        source = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\s*\n(.*?)\n---(?:\s*\n|\Z)", source, re.DOTALL)
        if not match:
            ERRORS.append(f"{path.relative_to(ROOT)}: missing front matter")
            continue
        try:
            metadata = load_yaml(match.group(1))
        except yaml.YAMLError as error:
            ERRORS.append(f"{path.relative_to(ROOT)}: invalid YAML ({error})")
            continue
        if not isinstance(metadata, dict):
            ERRORS.append(f"{path.relative_to(ROOT)}: front matter must be a mapping")
            continue
        results.append((path, metadata))
    return results


academic = load(ROOT / "_data/academic.yml") or {}
coursework = load(ROOT / "_data/coursework.yml") or []
if not isinstance(academic, dict):
    ERRORS.append("_data/academic.yml: expected a mapping")
if not isinstance(coursework, list):
    ERRORS.append("_data/coursework.yml: expected a list")
    coursework = []

selected_codes: set[str] = set()
for index, block in enumerate(coursework, start=1):
    if not isinstance(block, dict):
        ERRORS.append(f"_data/coursework.yml: category {index} is not a mapping")
        continue
    for course in block.get("courses", []) or []:
        if not isinstance(course, dict):
            ERRORS.append(f"_data/coursework.yml: category {index} has a non-mapping course")
            continue
        if "cv" in course and not isinstance(course["cv"], bool):
            ERRORS.append(f"_data/coursework.yml: {course.get('code', course.get('name', 'course'))} cv must be true/false")
        if course.get("cv") is True:
            if not course.get("code") or not course.get("name"):
                ERRORS.append(f"_data/coursework.yml: CV-selected courses require both code and name")
            else:
                selected_codes.add(str(course["code"]).strip())

for directory in ("_portfolio", "_talks", "_teaching"):
    for path, metadata in records(directory):
        for flag in ("homepage", "cv"):
            if flag in metadata and not isinstance(metadata[flag], bool):
                ERRORS.append(f"{path.relative_to(ROOT)}: {flag} must be true/false")
        if metadata.get("cv") is True:
            required = {"_portfolio": ("permalink", "completion_term", "paperurl"),
                        "_talks": ("permalink", "date", "venue"),
                        "_teaching": ("permalink", "date", "term", "role", "venue")}[directory]
            for field in required:
                if not metadata.get(field):
                    ERRORS.append(f"{path.relative_to(ROOT)}: CV inclusion requires {field}")

web_cv = (ROOT / "_pages/cv.md").read_text(encoding="utf-8")
if 'where: "cv", true' not in web_cv or "site.data.coursework" not in web_cv:
    ERRORS.append("_pages/cv.md: expected to render collection and selected coursework records dynamically")

latex_path = ROOT / "files/cv.tex"
latex = latex_path.read_text(encoding="utf-8") if latex_path.exists() else ""
coursework_section = re.search(r"\\section\{Selected Mathematics Coursework\}(.*?)\\section\{Talks\}", latex, re.DOTALL)
section_text = coursework_section.group(1) if coursework_section else ""
latex_codes = {
    code.strip()
    for code in re.findall(r"\\textbf\{([^{}]+)\}", section_text)
    if re.fullmatch(r"(?:[A-Z][A-Z0-9-]*\s+)?[A-Z0-9]+", code.strip())
}
display_codes = {re.sub(r"^MATH\s+", "", code) for code in selected_codes}
if display_codes != latex_codes:
    ERRORS.append(f"files/cv.tex: selected coursework display codes differ from source data (data-only {sorted(display_codes-latex_codes)}, CV-only {sorted(latex_codes-display_codes)})")

application_path = ROOT / "files/cv_application.tex"
application_latex = application_path.read_text(encoding="utf-8") if application_path.exists() else ""
for planned in ("MATH 236", "MATH 110", "MATH H185"):
    if planned in application_latex:
        ERRORS.append(f"files/cv_application.tex: backend-only planned coursework leaked into application CV ({planned})")

math_text = []
for value in re.findall(r"\$[^$]+\$|\\\(.+?\\\)", latex, re.DOTALL):
    math_text.append(value)
remainder = re.sub(r"\$[^$]+\$|\\\(.+?\\\)", "", latex, flags=re.DOTALL)
if "$" in remainder or r"\(" in remainder or r"\)" in remainder:
    ERRORS.append("files/cv.tex: unmatched explicit math delimiter")

if ERRORS:
    print("Academic data validation failed:")
    for error in ERRORS:
        print(f" - {error}")
    raise SystemExit(1)

print(f"Academic data validation passed: {len(selected_codes)} CV-selected courses and collection inclusion flags are consistent.")
