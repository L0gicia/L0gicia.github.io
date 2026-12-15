#!/usr/bin/env python3
"""Create a bounded, advisory-only review of academic metadata and public links."""
from __future__ import annotations

import argparse
import datetime as dt
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

PACIFIC = ZoneInfo("America/Los_Angeles")
TERM_END = {"Spring": (5, 31), "Summer": (8, 31), "Fall": (12, 31)}
TERM_GRACE_DAYS = 60
PROFILE_AGE_MONTHS = 18
REQUEST_LIMIT = 60
REQUEST_TIMEOUT = 8
REQUEST_DELAY = 1
RETRIES = 2
USER_AGENT = "AcademicSiteMaintenance/1.0"


def term_end_date(term: str) -> dt.date | None:
    """Return a conservative calendar proxy, not an asserted official term date."""
    match = re.fullmatch(r"\s*(Spring|Summer|Fall)\s+(20\d{2})\s*", term, re.I)
    if not match:
        return None
    season = match.group(1).title()
    month, day = TERM_END[season]
    return dt.date(int(match.group(2)), month, day)


def course_review(course: dict, group: dict, today: dt.date) -> str | None:
    status = str(course.get("status", group.get("status", ""))).lower()
    if status not in {"planned", "ongoing"}:
        return None
    term = str(course.get("term", ""))
    end = term_end_date(term)
    label = course.get("code") or course.get("name") or "course"
    if end is None:
        return f"Manual review: {label} has {status} status and unrecognized/ambiguous term {term!r}; no date judgment made."
    if today > end + dt.timedelta(days=TERM_GRACE_DAYS):
        return f"Review possibly stale {status} record {label} ({term}); season-end proxy plus {TERM_GRACE_DAYS}-day grace has passed."
    return None


def _month_index(year: int, month: int) -> int:
    return year * 12 + month - 1


def rotate_urls(urls: list[str], today: dt.date, limit: int = REQUEST_LIMIT) -> list[str]:
    """Choose a deterministic monthly window so capped lists do not starve."""
    if limit <= 0 or not urls:
        return []
    count = min(limit, len(urls))
    start = ((_month_index(today.year, today.month) - 1) * limit) % len(urls)
    return [urls[(start + offset) % len(urls)] for offset in range(count)]


def profile_reviews(data: dict, today: dt.date) -> list[str]:
    """Suggest reviews only for explicit dates; elapsed time is not a factual error."""
    lines = []
    profile = data.get("profile", {})
    updated = profile.get("cv_updated") or profile.get("updated") or profile.get("last_updated")
    if updated:
        match = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d{2})\b", str(updated), re.I)
        if not match:
            lines.append(f"Manual review: profile update date {updated!r} has an unrecognized format.")
        else:
            month = dt.datetime.strptime(match.group(1).title(), "%B").month
            age = _month_index(today.year, today.month) - _month_index(int(match.group(2)), month)
            if age > PROFILE_AGE_MONTHS:
                lines.append(f"Review profile/CV freshness: explicit update marker {updated!r} is over {PROFILE_AGE_MONTHS} months old; age alone does not indicate incorrect content.")
    for education in data.get("education", []):
        details = str(education.get("details", ""))
        match = re.search(r"\bExpected\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d{2})\b", details, re.I)
        if match:
            year = int(match.group(2))
            month = dt.datetime.strptime(match.group(1).title(), "%B").month
            expected_month = _month_index(year, month)
            if _month_index(today.year, today.month) > expected_month + 3:
                lines.append(f"Review expected completion date for {education.get('institution', 'education record')}: {match.group(0)} is more than three months in the past.")
    return lines


def site_origin(config: dict) -> tuple[str, str]:
    parsed = urllib.parse.urlsplit(str(config.get("url", "")))
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("_config.yml must define an absolute HTTP(S) url")
    base_path = "/" + str(config.get("baseurl", "")).strip("/") if config.get("baseurl") else ""
    return f"{parsed.scheme}://{parsed.netloc}", base_path.rstrip("/")


def is_internal(url: str, origin: str, base_path: str) -> bool:
    parsed = urllib.parse.urlsplit(url)
    canonical = urllib.parse.urlsplit(origin)
    if parsed.scheme not in ("http", "https") or parsed.hostname != canonical.hostname:
        return False
    if parsed.port != canonical.port:
        return False
    return not base_path or parsed.path == base_path or parsed.path.startswith(base_path + "/")


def collect_sources(root: Path) -> list[Path]:
    found = []
    for directory in ("_data", "_pages", "_portfolio", "_talks", "_teaching", "_academic_records"):
        path = root / directory
        if path.exists():
            found.extend(
                p for p in path.rglob("*")
                if p.is_file() and p.suffix.lower() in {".md", ".yml", ".yaml"}
                and not p.relative_to(root).as_posix().startswith("_data/comments/")
            )
    return sorted(set(found))


def classify_http(code: int) -> str:
    if code in (404, 410):
        return f"not found (HTTP {code}; confirm manually)"
    if code in (401, 403):
        return f"access denied/authentication required (HTTP {code}; manual review)"
    if code == 429:
        return "rate limited (HTTP 429; retry in a later run)"
    if code >= 500:
        return f"server/transient failure (HTTP {code}; retry in a later run)"
    return f"HTTP error {code} (manual review)"


def check_url(url: str, opener=urllib.request.urlopen, sleep=time.sleep, attempts: int = RETRIES) -> str:
    last = "network or timeout failure"
    for attempt in range(attempts):
        if attempt:
            sleep(1)
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
        try:
            with opener(request, timeout=REQUEST_TIMEOUT) as response:
                return f"reachable (HTTP {response.status})"
        except urllib.error.HTTPError as error:
            result = classify_http(error.code)
            if error.code in (404, 410, 401, 403, 429) or error.code < 500:
                return result
            last = result
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last = f"network/timeout inconclusive ({type(error).__name__})"
    return last


def build_report(root: Path, today: dt.date, opener=urllib.request.urlopen, sleep=time.sleep, limit: int = REQUEST_LIMIT) -> str:
    if limit < 0 or limit > REQUEST_LIMIT:
        raise ValueError(f"URL limit must be between 0 and {REQUEST_LIMIT}")
    config = yaml.safe_load((root / "_config.yml").read_text(encoding="utf-8")) or {}
    origin, base_path = site_origin(config)
    coursework = yaml.safe_load((root / "_data/coursework.yml").read_text(encoding="utf-8")) or []
    academic = yaml.safe_load((root / "_data/academic.yml").read_text(encoding="utf-8")) or {}
    findings = []
    for group in coursework:
        for course in group.get("courses", []):
            review = course_review(course, group, today)
            if review:
                findings.append(review)
            if not course.get("name") or not course.get("term"):
                findings.append(f"Manual metadata review: missing course name or term in {group.get('category', 'category')}.")
    findings.extend(profile_reviews(academic, today))
    url_sources: dict[str, set[str]] = {}
    for source in collect_sources(root):
        for raw_url in re.findall(r"https?://[^\s\"'< >\])}]+", source.read_text(encoding="utf-8")):
            url = raw_url.rstrip(".,;")
            if not is_internal(url, origin, base_path):
                url_sources.setdefault(url, set()).add(source.relative_to(root).as_posix())
    urls = sorted(url_sources)
    checked = rotate_urls(urls, today, limit)
    skipped = len(urls) - len(checked)
    rotation_offset = ((_month_index(today.year, today.month) - 1) * limit) % max(1, len(urls))
    lines = ["# Monthly academic maintenance advisory", "", f"Generated using {today.isoformat()} (`America/Los_Angeles`).", "", "## Summary", "", "- Course term and explicitly dated profile reviews: completed; no academic facts were changed.", f"- External URL checks: {len(checked)} of {len(urls)} selected, capped at {limit} (maximum {REQUEST_LIMIT}); internal links excluded using `_config.yml` origin/base path.", f"- Monthly rotation starts at sorted URL offset {rotation_offset}; capped URLs are revisited in a fair deterministic window.", f"- URLs skipped due to the cap: {skipped}.", "- Results are advisory. A reported HTTP 404/410 is a candidate for manual confirmation, not an automatic content change.", "", "## Academic metadata review", ""]
    if findings:
        lines.extend(f"- {item}" for item in findings)
    else:
        lines.append("- No date-based review candidates or missing course name/term fields found.")
    lines.extend(["", "## External links", ""])
    for index, url in enumerate(checked):
        result = check_url(url, opener=opener, sleep=sleep)
        sources = ", ".join(sorted(url_sources[url]))
        lines.append(f"- {url} (source: {sources}): {result}")
        if index + 1 < len(checked):
            sleep(REQUEST_DELAY)
    if skipped:
        lines.append(f"- {skipped} additional URLs were not examined due to the cap.")
    inconclusive = sum("inconclusive" in line or "retry in a later run" in line or "manual review" in line for line in lines)
    confirmed = sum("not found (HTTP" in line for line in lines)
    lines.extend(["", "## Completion", "", f"- Completed URL checks: {len(checked)}; confirmed 404/410 candidates: {confirmed}; inconclusive/manual-review results: {inconclusive}; not examined: {skipped}.", "- Dependency advisory tools run separately in the workflow; inspect each attached report and its recorded status. Outdated does not mean vulnerable.", "- The free version/advisory tools do not exhaustively report registry deprecation notices; check provider notices and release notes during human review.", "- No academic facts or dependencies are changed by this report."])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--today", help="Inject an ISO date for deterministic checks (defaults to Pacific today).")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--limit", type=int, default=REQUEST_LIMIT, help=f"Maximum external links to check (0–{REQUEST_LIMIT}).")
    args = parser.parse_args()
    today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(PACIFIC).date()
    output = args.output or args.root / "maintenance-artifacts" / "maintenance-report.md"
    try:
        report = build_report(args.root, today, limit=args.limit)
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"Monthly report incomplete: {type(error).__name__}: {error}")
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    checked = sum(1 for line in report.splitlines() if line.startswith("- http"))
    print(f"Wrote {output.name}; {checked} external URLs examined. Review the report's Completion section for inconclusive/skipped results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
