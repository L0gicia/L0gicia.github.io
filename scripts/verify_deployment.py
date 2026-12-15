#!/usr/bin/env python3
"""Compare a deployed site to its exact Pages artifact, with bounded retries."""
import argparse
import hashlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.canonical = None
        self.refresh = None

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "link" and "canonical" in data.get("rel", "").split():
            self.canonical = data.get("href")
        if tag == "meta" and data.get("http-equiv", "").lower() == "refresh":
            self.refresh = data.get("content")
        if tag in ("a", "link", "script"):
            url = data.get("src") if tag == "script" else data.get("href")
            if url:
                self.links.append(url)


def parse(data):
    result = Links()
    result.feed(data.decode("utf-8"))
    return result


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "AcademicSiteVerification/1.0", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read()


def verify(root, origin, sha):
    errors = []
    routes = ["/", "/portfolio/", "/talks/", "/teaching/", "/coursework/", "/cv/"]
    for file in root.rglob("*.html"):
        page = parse(file.read_bytes())
        if page.refresh:
            relative = file.relative_to(root).as_posix()
            route = "/" + (relative[:-len("index.html")] if relative.endswith("/index.html") else relative)
            if route not in routes:
                routes.append(route)
    home = None
    for route in routes:
        file = root / (route.lstrip("/") + ("index.html" if route.endswith("/") else ""))
        try:
            expected = parse(file.read_bytes())
            actual = parse(fetch(urllib.parse.urljoin(origin, route)))
            if not expected.canonical or expected.canonical != actual.canonical:
                errors.append(f"{route}: canonical target differs from artifact")
            if expected.refresh != actual.refresh:
                errors.append(f"{route}: redirect target differs from artifact")
            if route == "/":
                home = actual
        except (OSError, urllib.error.URLError, UnicodeError) as error:
            errors.append(f"{route}: unavailable or invalid ({type(error).__name__})")
    if home is not None:
        for route in routes[1:6]:
            if not any(urllib.parse.urlsplit(url).path == route for url in home.links):
                errors.append(f"Homepage navigation lacks {route}")
        for asset in ("/assets/css/main.css", "/assets/js/main.min.js"):
            matches = [url for url in home.links if urllib.parse.urlsplit(url).path == asset]
            if len(matches) != 1 or urllib.parse.parse_qs(urllib.parse.urlsplit(matches[0]).query).get("v") != [sha]:
                errors.append(f"{asset}: missing or incorrect deployment SHA")
                continue
            try:
                live = fetch(urllib.parse.urljoin(origin, urllib.parse.urlsplit(matches[0]).path + "?v=" + sha))
                expected = (root / asset.lstrip("/")).read_bytes()
                if hashlib.sha256(live).digest() != hashlib.sha256(expected).digest():
                    errors.append(f"{asset}: bytes differ from artifact")
            except (OSError, urllib.error.URLError):
                errors.append(f"{asset}: unavailable")
    pdfs = [root / "files/cv.pdf"] + sorted((root / "files").glob("*.pdf"))
    for file in dict.fromkeys(pdfs):
        try:
            live = fetch(urllib.parse.urljoin(origin, "/files/" + urllib.parse.quote(file.name)))
            if hashlib.sha256(live).digest() != hashlib.sha256(file.read_bytes()).digest():
                errors.append(f"{file.name}: PDF bytes differ from artifact")
        except (OSError, urllib.error.URLError):
            errors.append(f"{file.name}: PDF unavailable")
    try:
        fetch(urllib.parse.urljoin(origin, "/__dev/style-guide/"))
        errors.append("Development styleguide is publicly reachable")
    except urllib.error.HTTPError as error:
        if error.code != 404:
            errors.append(f"Styleguide absence inconclusive (HTTP {error.code})")
    except urllib.error.URLError:
        errors.append("Styleguide absence inconclusive (network error)")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", required=True, type=Path)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--attempts", type=int, default=5, choices=range(1, 6))
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.sha):
        parser.error("SHA must be a full lowercase commit hash")
    if urllib.parse.urlsplit(args.origin).scheme not in ("http", "https") or not urllib.parse.urlsplit(args.origin).netloc:
        parser.error("origin must be an absolute HTTP(S) URL")
    for attempt in range(args.attempts):
        errors = verify(args.artifact, args.origin, args.sha)
        if not errors:
            print(f"Verified deployed routes, assets and PDFs against artifact for {args.sha}.")
            return 0
        if attempt + 1 < args.attempts:
            time.sleep(15)
    print("Deployment verification failed or remains inconclusive:\n" + "\n".join(errors), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
