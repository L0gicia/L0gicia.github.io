#!/usr/bin/env python3
"""Exercise future academic growth in an isolated, disposable repository copy."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

import yaml

ROOT = Path(__file__).resolve().parents[1]
FUTURE_GROWTH_BROWSER_TESTS = {
    "@synthetic-growth isolated future sections, course lifecycle, and selected records render through browser UI",
    "@synthetic-growth no-JavaScript future coursework and generated routes retain all content",
}


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> None:
    print("$ " + " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, env=env, check=True)


def verify_future_growth_browser_report(report: dict) -> None:
    """Require both named synthetic cases to pass in the isolated Chromium run."""
    errors = []
    stats = report.get("stats", {})
    if stats.get("expected") != len(FUTURE_GROWTH_BROWSER_TESTS):
        errors.append(f"expected {len(FUTURE_GROWTH_BROWSER_TESTS)} executed browser tests, got {stats.get('expected')!r}")
    for key in ("skipped", "unexpected", "flaky"):
        if stats.get(key, 0) != 0:
            errors.append(f"browser report has {stats[key]} {key} tests")

    specs = []

    def collect(suites):
        for suite in suites:
            specs.extend(suite.get("specs", []))
            collect(suite.get("suites", []))

    collect(report.get("suites", []))
    observed_titles = [spec.get("title") for spec in specs]
    if set(observed_titles) != FUTURE_GROWTH_BROWSER_TESTS or len(observed_titles) != len(FUTURE_GROWTH_BROWSER_TESTS):
        errors.append("browser report test identities differ from the two required synthetic-growth cases")
    for spec in specs:
        if spec.get("title") not in FUTURE_GROWTH_BROWSER_TESTS:
            continue
        if spec.get("ok") is not True:
            errors.append(f"synthetic browser test did not pass: {spec.get('title')!r}")
        tests = spec.get("tests", [])
        if len(tests) != 1 or tests[0].get("projectName") != "chromium":
            errors.append(f"synthetic browser test did not run exactly once in Chromium: {spec.get('title')!r}")
            continue
        results = tests[0].get("results", [])
        if tests[0].get("status") != "expected" or len(results) != 1 or results[0].get("status") != "passed":
            errors.append(f"synthetic browser test result was not a single pass: {spec.get('title')!r}")
    if errors:
        raise RuntimeError("isolated future-growth browser acceptance failed: " + "; ".join(errors))


def front_matter(meta: dict, body: str = "") -> str:
    return "---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True) + "---\n\n" + body


def exercise(root: Path, keep: bool = False) -> None:
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "node_modules", ".bundle", "_site*", "test-results", "__pycache__"), dirs_exist_ok=True)
    if os.environ.get("RUN_SYNTHETIC_BROWSER") == "1":
        dependencies = ROOT / "node_modules"
        if not dependencies.is_dir():
            raise RuntimeError("hosted browser scenario expects npm ci to install Playwright in the checkout")
        (root / "node_modules").symlink_to(dependencies, target_is_directory=True)
    registry_path = root / "_data/academic_sections.yml"
    registry = yaml.safe_load(registry_path.read_text())
    section_definitions = [
        ("publications", "/publications/", "Publication-list synthetic section", "publication-list"),
        ("mathematical-notes", "/mathematical-notes/", "Long-form synthetic section", "long-form"),
        ("teaching-resources", "/teaching-resources/", "Card-grid synthetic section", "card-grid"),
        ("software", "/software/", "Chronological synthetic section", "chronological"),
        ("awards-honors", "/awards-honors/", "Structured synthetic section", "structured-records"),
    ]
    for offset, (section_id, route, title, presentation) in enumerate(section_definitions, start=6):
        section = next(item for item in registry if item["id"] == section_id)
        section.update(active=True, nav_order=offset, home=False)
        page_data = {"layout": "single", "title": title, "permalink": route, "section_id": section_id}
        if section_id == "mathematical-notes":
            page_data["navigation_label"] = "Synthetic Mathematical Notes and Extended Research Resources"
        (root / "_pages" / f"{section_id}.md").write_text(front_matter(page_data, "{% include academic/section.html section_id=page.section_id %}\n"))
    registry_path.write_text(yaml.safe_dump(registry, sort_keys=False, allow_unicode=True))

    # Retain the source-PDF inventory while adding only an isolated fixture.
    pdf_manifest = root / "scripts/pdf-integrity.json"
    integrity = json.loads(pdf_manifest.read_text())
    integrity["generated"] = ["cv.pdf", "cv_application.pdf", "synthetic-future.pdf"]
    pdf_manifest.write_text(json.dumps(integrity, indent=2) + "\n")

    coursework_path = root / "_data/coursework.yml"
    coursework = yaml.safe_load(coursework_path.read_text())
    synthetic_course = {"code": "FUTURE 501A", "name": "Synthetic Future Course", "term": "Synthetic Term", "cv": True, "mathematical_topics": ["Analysis", "Logic"]}
    for status, term in (("planned", "Synthetic Planned"), ("ongoing", "Synthetic Ongoing"), ("completed", "Synthetic Completed")):
        coursework.append({"category": f"Synthetic Scenario {status.title()}", "level": "graduate", "status": status, "courses": [{**synthetic_course, "term": term}]})
    coursework.append({"category": "Synthetic Retake Scenario", "level": "upper-division", "status": "completed", "courses": [
        {"code": "MATH H104", "name": "Synthetic Future Retake", "term": "Spring 2027"},
        {"code": "MATH H113", "name": "Synthetic Same-Code Different Term", "term": "Spring 2027"},
    ]})
    coursework_path.write_text(yaml.safe_dump(coursework, sort_keys=False, allow_unicode=True))

    # Existing CV coursework grouping selects graduate records in all three lifecycle states.
    (root / "files/synthetic-future.pdf").write_bytes(b"%PDF-1.4\n% synthetic isolated test fixture\n%%EOF\n")
    (root / "_portfolio/synthetic-growth.md").write_text(front_matter({"title": "Synthetic Research Growth Scenario", "collection": "portfolio", "permalink": "/portfolio/synthetic-growth/", "date": "2026-06-01", "project_order": 999, "project_type": "Synthetic fixture", "academic_context": "Isolated validation scenario", "completion_term": "Synthetic Term", "excerpt": "Synthetic scenario record.", "paperurl": "/files/synthetic-future.pdf", "homepage": True, "cv": True, "cv_title": "Synthetic CV Project"}, "Synthetic-only body.\n"))
    (root / "_talks/synthetic-growth.md").write_text(front_matter({"title": "Synthetic Future Talk", "collection": "talks", "permalink": "/talks/synthetic-growth/", "date": dt.date(2026, 6, 2), "venue": "Synthetic Venue", "summary": "Synthetic talk fixture.", "cv": True}, "Synthetic-only talk.\n"))
    (root / "_teaching/synthetic-growth.md").write_text(front_matter({"title": "Synthetic Future Teaching", "collection": "teaching", "permalink": "/teaching/synthetic-growth/", "date": dt.date(2026, 6, 3), "term": "Synthetic Term", "role": "Synthetic Teaching Role", "venue": "Synthetic Venue", "course": "Synthetic Course", "summary": "Synthetic teaching fixture.", "cv": True}, "Synthetic-only teaching.\n"))
    academic_path = root / "_data/academic.yml"
    academic = yaml.safe_load(academic_path.read_text())
    academic["honors"].append("Synthetic Future Honor")
    academic_path.write_text(yaml.safe_dump(academic, sort_keys=False, allow_unicode=True))

    for section_id, route, _, _ in section_definitions:
        if section_id in {"publications", "mathematical-notes"}:
            continue
        record_slug = "synthetic-" + section_id
        record = {"title": f"Synthetic {section_id} record", "collection": "academic_records", "permalink": f"/{section_id}/{record_slug}/", "section_ids": [section_id], "record_type": "Synthetic fixture", "date": "2026-06-04", "summary": "Synthetic record used only in the isolated pipeline.", "resources": [{"label": "Synthetic PDF", "url": "/files/synthetic-future.pdf", "primary": True}, {"label": "Synthetic companion resource", "url": "/files/synthetic-future.pdf"}], "homepage": False, "cv": True, "work_id": f"synthetic-work-{section_id}", "lifecycle": [{"stage": "project", "status": "ongoing"}]}
        (root / "_academic_records" / f"{record_slug}.md").write_text(front_matter(record, "Synthetic-only lifecycle record.\n"))
    evolving = {"title": "Synthetic Evolving Work", "collection": "academic_records", "permalink": "/publications/synthetic-evolving-work/", "section_ids": ["publications", "mathematical-notes"], "record_type": "Synthetic lifecycle fixture", "date": "2026-06-04", "summary": "One synthetic work progressing through project, preprint, and publication stages.", "resources": [{"label": "Synthetic manuscript PDF", "url": "/files/synthetic-future.pdf", "primary": True}, {"label": "Synthetic code archive", "url": "/files/synthetic-future.pdf"}], "homepage": True, "cv": True, "mathematical": True, "mathjax": True, "work_id": "synthetic-evolving-work", "lifecycle": [{"stage": "project", "status": "completed", "date": "2026-01-15"}, {"stage": "preprint", "status": "completed", "date": "2026-03-10", "identifier": "synthetic:preprint"}, {"stage": "publication", "status": "completed", "date": "2026-06-04", "venue": "Synthetic Venue", "identifier": "synthetic:publication"}]}
    (root / "_academic_records/synthetic-evolving-work.md").write_text(front_matter(evolving, "Synthetic-only evolving work. Formula: $x^2 + 1$.\n"))
    synthetic_retake_notes = {"title": "Synthetic MATH H104 Spring 2027 Notes", "collection": "academic_records", "permalink": "/mathematical-notes/synthetic-math-h104-spring-2027/", "section_ids": ["mathematical-notes"], "record_type": "Lecture notes", "context": "Synthetic · Spring 2027", "summary": "Isolated retake-link fixture.", "resources": [{"label": "Synthetic PDF", "url": "/files/synthetic-future.pdf", "primary": True}], "homepage": False, "cv": False, "work_id": "synthetic-math-h104-spring-2027-notes", "coursework_code": "MATH H104", "coursework_term": "Spring 2027", "mathematical": True}
    (root / "_academic_records/synthetic-math-h104-spring-2027.md").write_text(front_matter(synthetic_retake_notes, "Synthetic-only notes used to verify course-and-term matching.\n"))

    run(["python3", "scripts/validate_content_schema.py"], root)
    run(["python3", "scripts/validate_pdf_integrity.py"], root)
    manifest_file = Path(tempfile.gettempdir()) / "future-content-site-manifest.json"
    run(["python3", "scripts/site_manifest.py", "--output", str(manifest_file)], root)
    cv_env = os.environ.copy()
    run(["python3", "scripts/generate_cv.py"], root, cv_env)
    run(["python3", "scripts/validate_academic_sync.py"], root)
    tex = (root / "files/cv.tex").read_text()
    for expected in ("FUTURE 501A", "Synthetic CV Project", "Synthetic Future Talk", "Synthetic Teaching Role", "Synthetic Future Honor", "Synthetic Evolving Work", "Synthetic software record"):
        if expected not in tex:
            raise RuntimeError(f"generated LaTeX CV is missing synthetic scenario data: {expected}")
    run(["python3", "scripts/build_cv_pdf.py", "--write"], root, cv_env)
    pdf_text = subprocess.run(["pdftotext", "-layout", str(root / "files/cv.pdf"), "-"], cwd=root, check=True, capture_output=True, text=True).stdout
    if "FUTURE 501A" not in pdf_text or "Synthetic Future Talk" not in pdf_text or "Synthetic Evolving Work" not in pdf_text:
        raise RuntimeError("compiled synthetic PDF CV omitted future scenario facts")
    jekyll_env = os.environ.copy()
    jekyll_env["SITE_DIR"] = str(root / "_site-synthetic")
    jekyll_env["SITE_CONFIG"] = str(root / "_config.browser-tests.yml")
    jekyll_env["BUNDLE_GEMFILE"] = str(ROOT / "Gemfile")
    scenario_sha = "b" * 40
    (root / "_config.synthetic.yml").write_text(f'asset_version: "{scenario_sha}"\n')
    run(["bundle", "exec", "jekyll", "build", "--strict_front_matter", "--config", "_config.yml,_config.browser-tests.yml,_config.synthetic.yml", "--destination", "_site-synthetic"], root, jekyll_env)
    run(["python3", "scripts/site_manifest.py", "--site", "_site-synthetic"], root)
    run(["node", "scripts/validate_internal_links.js"], root, jekyll_env)
    run(["ruby", "scripts/validate_redirects.rb", "_site-synthetic"], root, jekyll_env)
    from verify_deployment import verify
    server = subprocess.Popen(["python3", "-m", "http.server", "4175", "--bind", "127.0.0.1", "--directory", str(root / "_site-synthetic")], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        origin = "http://127.0.0.1:4175"
        for _ in range(40):
            try:
                urllib.request.urlopen(origin, timeout=1).close()
                break
            except OSError:
                time.sleep(0.25)
        def local_fetch(url: str) -> bytes:
            try:
                with urllib.request.urlopen(url, timeout=3) as response:
                    return response.read()
            except urllib.error.HTTPError:
                raise
        manifest = json.loads(manifest_file.read_text())
        integrity = json.loads((root / "scripts/pdf-integrity.json").read_text())
        errors = verify(root / "_site-synthetic", origin, scenario_sha, local_fetch, root, manifest, integrity)
        if errors:
            raise RuntimeError("isolated live route/asset/PDF verification failed: " + "; ".join(errors))
    finally:
        server.terminate()
        server.wait(timeout=5)
    if os.environ.get("RUN_SYNTHETIC_BROWSER") == "1":
        browser_env = os.environ.copy()
        browser_env["PLAYWRIGHT_SITE_DIR"] = str(root / "_site-synthetic")
        browser_env["SITE_MANIFEST_PATH"] = str(manifest_file)
        browser_report = root / "future-growth-browser-results.json"
        browser_env["PLAYWRIGHT_JSON_OUTPUT_NAME"] = str(browser_report)
        run(["npx", "playwright", "test", "tests/browser/future-growth.spec.js", "--project=chromium", "--grep", "@synthetic-growth", "--reporter=list,json"], root, browser_env)
        verify_future_growth_browser_report(json.loads(browser_report.read_text()))
    site_manifest = json.loads(manifest_file.read_text())
    expected_routes = [route for _, route, _, _ in section_definitions]
    if not all(route in site_manifest["routes"] and route in site_manifest["navigation_routes"] for route in expected_routes):
        raise RuntimeError("source manifest omitted one or more newly activated sections")
    for route in expected_routes:
        page = root / "_site-synthetic" / route.lstrip("/") / "index.html"
        if not page.exists():
            raise RuntimeError(f"generated synthetic section route is missing: {route}")
    home = (root / "_site-synthetic/index.html").read_text()
    cv_page = (root / "_site-synthetic/cv/index.html").read_text()
    if "Synthetic Research Growth Scenario" not in home or "Synthetic Evolving Work" not in home:
        raise RuntimeError("homepage did not render selected synthetic academic records")
    for expected in ("Synthetic CV Project", "Synthetic Future Talk", "Synthetic Teaching Role", "Synthetic Evolving Work"):
        if expected not in cv_page:
            raise RuntimeError(f"web CV is missing synthetic scenario data: {expected}")
    if not (root / "_site-synthetic/files/synthetic-future.pdf").is_file():
        raise RuntimeError("synthetic PDF resource is missing from the isolated localhost acceptance build")
    if keep:
        print(f"Synthetic scenario copy retained at {root}")
    elif os.environ.get("RUN_SYNTHETIC_BROWSER") == "1":
        print("Synthetic academic growth passed strict schema, CV generation, strict Jekyll, exact route inventory, link/resource checks, local live verification, and browser rendering; all fixture bytes remain in the disposable copy and are never published.")
    else:
        print("Non-browser synthetic academic growth passed strict schema, CV generation, strict Jekyll, exact route inventory, link/resource checks, and local live verification; browser acceptance was not run, and all fixture bytes remain in the disposable copy and are never published.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep", action="store_true", help="retain the isolated copy for debugging")
    args = parser.parse_args()
    if args.keep:
        destination = Path(tempfile.mkdtemp(prefix="future-academic-growth-")) / "repository"
        exercise(destination, keep=True)
    else:
        with tempfile.TemporaryDirectory(prefix="future-academic-growth-") as temporary:
            exercise(Path(temporary) / "repository")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
