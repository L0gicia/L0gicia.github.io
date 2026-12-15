#!/usr/bin/env python3
"""Produce a bounded, advisory-only review of public academic links and terms."""
import datetime
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]
sources = [root / "_data/coursework.yml", root / "_data/academic.yml"]
for directory in ("_portfolio", "_talks", "_teaching"):
    sources.extend(sorted((root / directory).glob("*.md")))
urls = set()
for source in sources:
    urls.update(re.findall(r"https?://[^\s\"'<>\])}]+", source.read_text(encoding="utf-8")))
urls = sorted(url.rstrip(".,;") for url in urls if not url.startswith("https://l0gicia.github.io/"))
lines = ["# Monthly academic maintenance advisory", "", "External results are advisory; access restrictions and temporary failures need manual review.", ""]
year = datetime.date.today().year
for block in yaml.safe_load((root / "_data/coursework.yml").read_text(encoding="utf-8")):
    for course in block.get("courses", []):
        status = course.get("status", block.get("status"))
        term = str(course.get("term", ""))
        years = [int(value) for value in re.findall(r"\b20\d{2}\b", term)]
        if status in ("planned", "ongoing") and years and max(years) < year:
            lines.append(f"- Review possibly stale {status} term: {course.get('code', course.get('name', 'course'))} ({term}).")
        if not course.get("name") or not term:
            lines.append(f"- Review missing course name or term in {block.get('category', 'category')}.")
lines.extend(["", "## External links", ""])
limit = 60
for url in urls[:limit]:
    result = "inconclusive"
    for attempt in range(2):
        time.sleep(1)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "AcademicSiteMaintenance/1.0"}, method="GET")
            with urllib.request.urlopen(request, timeout=8) as response:
                result = f"reachable (HTTP {response.status})"
            break
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                result = f"not found (HTTP {error.code}; confirm manually)"
                break
            result = f"inconclusive (HTTP {error.code}; access restriction, rate limit or transient failure possible)"
            if error.code < 500:
                break
        except (urllib.error.URLError, TimeoutError, OSError):
            result = "inconclusive (network or timeout)"
    lines.append(f"- {url}: {result}")
if len(urls) > limit:
    lines.append(f"- {len(urls) - limit} additional URLs were not checked due to the request limit.")
lines.extend(["", "No academic facts are changed automatically. Check current status, missing metadata, dependency advisories and provider access manually."])
report = root / "maintenance-artifacts" / "maintenance-report.md"
report.parent.mkdir(exist_ok=True)
report.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {report.name}; {min(len(urls), limit)} external URLs checked.")
