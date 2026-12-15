#!/usr/bin/env python3
"""Assert each generated page uses the exact expected deployment asset version."""
import os
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from html.parser import HTMLParser

expected = os.environ.get("GITHUB_SHA", "")
if not re.fullmatch(r"[0-9a-f]{40}", expected):
    raise SystemExit("GITHUB_SHA must be a full lowercase commit SHA")
files = list(Path("_site").rglob("*.html"))
checked = 0
errors = []
class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        url = attrs.get("href") if tag == "link" and "stylesheet" in attrs.get("rel", "").lower().split() else attrs.get("src") if tag == "script" else None
        if url and re.search(r"/assets/(?:css/main\.css|js/main\.min\.js)(?:\?|$)", url):
            self.urls.append(url)

for file in files:
    html = file.read_text(encoding="utf-8")
    parser = AssetParser()
    parser.feed(html)
    for url in parser.urls:
        checked += 1
        if parse_qs(urlsplit(url).query).get("v") != [expected]:
            errors.append(f"{file}: unexpected version in {url}")
if checked == 0:
    errors.append("No versioned local CSS or JavaScript references found")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Validated {checked} local asset references against {expected}.")
