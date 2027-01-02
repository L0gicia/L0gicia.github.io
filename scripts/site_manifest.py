#!/usr/bin/env python3
"""Derive route, navigation and coursework expectations from canonical sources."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from .validate_content_schema import _front_matter, load_yaml
    from .site_routes import html_routes, route_output_path
except ImportError:
    from validate_content_schema import _front_matter, load_yaml
    from site_routes import html_routes, route_output_path


SOURCE_DIRECTORIES = ("_pages", "_portfolio", "_talks", "_teaching", "_academic_records", "_posts")
STATIC_HTML_ROUTES = ("/talkmap/map.html",)


def normalize_route(value: str) -> str:
    route = value.strip()
    if not route.startswith("/"):
        route = "/" + route
    if route != "/" and not route.endswith("/") and not route.lower().endswith(".html"):
        route += "/"
    return route


def normalize_alias(value: str) -> str:
    """Match jekyll-redirect-from's output for extensionless aliases."""
    route = value.strip()
    if not route.startswith("/"):
        route = "/" + route
    if not route.endswith("/") and not route.lower().endswith(".html") and not Path(route).suffix:
        route += ".html"
    return route


def build_manifest(root: Path) -> tuple[dict, list[str]]:
    root = root.resolve()
    errors: list[str] = []
    routes: dict[str, str] = {}
    pages: list[tuple[str, dict]] = []
    for directory in SOURCE_DIRECTORIES:
        folder = root / directory
        if not folder.exists():
            continue
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md", ".html"}:
                continue
            relative = path.relative_to(root).as_posix()
            try:
                metadata = _front_matter(path)
            except (OSError, ValueError, Exception) as error:
                errors.append(f"{relative}: cannot read route metadata ({type(error).__name__})")
                continue
            if not isinstance(metadata.get("permalink"), str) or not metadata["permalink"].strip():
                errors.append(f"{relative}: explicit permalink is required for route inventory")
                continue
            canonical = normalize_route(metadata["permalink"])
            if canonical in routes:
                errors.append(f"{relative}: route {canonical} also comes from {routes[canonical]}")
            else:
                routes[canonical] = relative
            pages.append((relative, metadata))
            aliases = metadata.get("redirect_from", [])
            if isinstance(aliases, str):
                aliases = [aliases]
            if not isinstance(aliases, list):
                errors.append(f"{relative}: redirect_from must be a list")
                continue
            for alias in aliases:
                if not isinstance(alias, str) or not alias.strip():
                    errors.append(f"{relative}: redirect alias must be a non-empty path")
                    continue
                normalized = normalize_alias(alias)
                if normalized in routes:
                    errors.append(f"{relative}: redirect {normalized} conflicts with {routes[normalized]}")
                else:
                    routes[normalized] = f"redirect from {relative}"

    for static_route in STATIC_HTML_ROUTES:
        if not (root / static_route.lstrip("/")).is_file():
            continue
        if static_route in routes:
            errors.append(f"{static_route}: static generated route conflicts with {routes[static_route]}")
        else:
            routes[static_route] = "tracked generated static HTML"

    data_dir = root / "_data"
    try:
        registry = load_yaml((data_dir / "academic_sections.yml").read_text(encoding="utf-8")) or []
        coursework = load_yaml((data_dir / "coursework.yml").read_text(encoding="utf-8")) or []
        academic_path = data_dir / "academic.yml"
        academic = load_yaml(academic_path.read_text(encoding="utf-8")) or {} if academic_path.exists() else {}
    except (OSError, Exception) as error:
        errors.append(f"_data: cannot read navigation/coursework sources ({type(error).__name__})")
        registry, coursework, academic = [], [], {}

    page_by_section: dict[str, list[tuple[str, dict]]] = {}
    for relative, metadata in pages:
        section_id = metadata.get("section_id")
        if isinstance(section_id, str):
            page_by_section.setdefault(section_id, []).append((relative, metadata))
    nav_items = [{"route": "/", "label": "Home", "order": 0, "source": "_pages"}]
    active_ids = set()
    if not isinstance(registry, list):
        errors.append("_data/academic_sections.yml: expected a list")
        registry = []
    for section in registry:
        if not isinstance(section, dict) or section.get("active") is not True:
            continue
        section_id = section.get("id")
        if not isinstance(section_id, str):
            continue
        active_ids.add(section_id)
        candidates = page_by_section.get(section_id, [])
        if len(candidates) != 1:
            errors.append(f"active section '{section_id}' maps to {len(candidates)} pages; expected exactly one")
            continue
        relative, metadata = candidates[0]
        order = section.get("nav_order")
        if not isinstance(order, int) or isinstance(order, bool):
            errors.append(f"active section '{section_id}' needs integer nav_order")
            continue
        label = metadata.get("navigation_label") or metadata.get("title")
        if not isinstance(label, str) or not label.strip():
            errors.append(f"{relative}: active section '{section_id}' needs a title or navigation_label")
            continue
        nav_items.append({"route": normalize_route(metadata["permalink"]), "label": label.strip(), "order": order, "source": relative})
    nav_items.sort(key=lambda item: item["order"])

    counts = Counter()
    by_level = Counter()
    by_status = Counter()
    cv_coursework = []
    cv_config = academic.get("cv", {}) if isinstance(academic, dict) else {}
    configured_groups = cv_config.get("coursework_groups", [])
    subject_mode = cv_config.get("coursework_mode") == "subject" and cv_config.get("coursework_subject_mode", {}).get("enabled") is True
    if isinstance(coursework, list):
        for category in coursework:
            if not isinstance(category, dict):
                continue
            level, status = category.get("level"), category.get("status")
            courses = category.get("courses")
            if not isinstance(courses, list):
                continue
            for course in courses:
                if not isinstance(course, dict):
                    continue
                counts["total"] += 1
                if isinstance(level, str):
                    by_level[level] += 1
                if isinstance(status, str):
                    by_status[status] += 1
                resolved_status = course.get("status", status)
                if course.get("cv") is True and (
                    subject_mode or any(
                        isinstance(group, dict) and group.get("status") == resolved_status and level in (group.get("levels") or [])
                        for group in configured_groups
                    )
                ):
                    cv_coursework.append({
                        "code": course.get("code", ""), "name": course.get("name", ""),
                        "term": course.get("term", ""), "status": resolved_status, "level": level,
                        "primary_topic": course.get("primary_mathematical_topic", ""),
                    })
    manifest = {
        "navigation": nav_items,
        "navigation_routes": [item["route"] for item in nav_items if item["route"] != "/"],
        "routes": sorted(routes),
        "canonical_routes": sorted(route for route, source in routes.items() if not source.startswith("redirect from ")),
        "redirect_routes": sorted(route for route, source in routes.items() if source.startswith("redirect from ")),
        "static_routes": sorted(route for route, source in routes.items() if source == "tracked generated static HTML"),
        "active_sections": sorted(active_ids),
        "coursework": {"total": counts["total"], "by_level": dict(by_level), "by_status": dict(by_status), "cv_selected": cv_coursework},
    }
    return manifest, errors


def validate_site(root: Path, site: Path, manifest: dict | None = None) -> list[str]:
    if manifest is None:
        manifest, errors = build_manifest(root)
    else:
        errors = []
    expected = set(manifest["routes"])
    actual = html_routes(site)
    for route in sorted(expected - actual):
        errors.append(f"{route}: source route is missing from generated site")
    for route in sorted(actual - expected):
        errors.append(f"{route}: generated HTML route has no canonical source or redirect")
    if "/__dev/style-guide/" in actual:
        errors.append("Development showcase route is present in the generated site")
    # The owner approved this standalone research note, not an indexed listing.
    note = "/notes/2027-01-01/"
    pdf = "/files/unlisted/2027-01-01/collatz-review-note.pdf"
    if note in expected:
        page = site / note.lstrip("/") / "index.html"
        if page.is_file() and '<meta name="robots" content="noindex, nofollow">' not in page.read_text(encoding="utf-8"):
            errors.append("Unlisted note is missing its noindex directive")
        for sitemap in (site / "sitemap.xml", site / "sitemap" / "index.html"):
            if not sitemap.is_file():
                errors.append(f"Cannot verify unlisted note exclusion: {sitemap.name} missing")
            elif any(route in sitemap.read_text(encoding="utf-8") for route in (note, pdf)):
                errors.append(f"Unlisted note or PDF appears in {sitemap.name}")
        source_pdf = root / pdf.lstrip("/")
        emitted_pdf = site / pdf.lstrip("/")
        if not emitted_pdf.is_file() or emitted_pdf.read_bytes() != source_pdf.read_bytes():
            errors.append("Unlisted note PDF missing or changed in generated site")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--site", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest, errors = build_manifest(args.root)
    if args.site:
        errors.extend(validate_site(args.root, args.site, manifest))
    if errors:
        print("Source manifest validation failed:\n" + "\n".join(f" - {item}" for item in errors), file=sys.stderr)
        return 1
    if args.site:
        print(f"Validated {len(manifest['routes'])} canonical and alias routes against source metadata.")
        return 0
    serialized = json.dumps(manifest, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")
        print(f"Wrote source-derived manifest for {len(manifest['routes'])} routes.")
    else:
        print(serialized, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
