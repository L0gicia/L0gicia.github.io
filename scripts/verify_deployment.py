#!/usr/bin/env python3
"""Compare deployed primary/detail/redirect HTML and assets to a Pages artifact."""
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


PRIMARY_ROUTES = ("/", "/portfolio/", "/talks/", "/teaching/", "/coursework/", "/cv/", "/terms/")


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


def route_for_html(path: Path, root: Path) -> str:
    relative = path.relative_to(root)
    if relative.name == "index.html":
        parent = relative.parent.as_posix()
        return "/" if parent == "." else f"/{parent}/"
    return "/" + relative.as_posix()


def verify(root: Path, origin: str, sha: str, fetcher=fetch):
    errors = []
    origin_parts = urllib.parse.urlsplit(origin)
    base_path = origin_parts.path.rstrip("/")
    site_origin = urllib.parse.urlunsplit((origin_parts.scheme, origin_parts.netloc, "", "", ""))

    def deployed_url(route):
        return site_origin + base_path + (route if route.startswith("/") else "/" + route)

    routes = list(PRIMARY_ROUTES)
    # Verify every generated redirect and all academic record detail routes, in addition
    # to the active primary pages. Collection HTML is small and directly serves content.
    for file in root.rglob("*.html"):
        route = route_for_html(file, root)
        parts = Path(route).parts
        is_detail = len(parts) > 2 and parts[1] in {"portfolio", "talks", "teaching"}
        if is_detail or parse(file.read_bytes()).refresh:
            if route not in routes:
                routes.append(route)

    live_pages = {}
    for route in routes:
        file_route = route.lstrip("/")
        file = root / (file_route + ("index.html" if route.endswith("/") else ""))
        try:
            expected_bytes = file.read_bytes()
            actual_bytes = fetcher(deployed_url(route))
            expected = parse(expected_bytes)
            actual = parse(actual_bytes)
            if not expected.canonical or expected.canonical != actual.canonical:
                errors.append(f"{route}: canonical target differs from artifact")
            if expected.refresh != actual.refresh:
                errors.append(f"{route}: redirect target differs from artifact")
            if expected_bytes != actual_bytes:
                errors.append(f"{route}: deployed HTML bytes differ from the same-run artifact")
            live_pages[route] = actual
        except urllib.error.HTTPError as error:
            errors.append(f"{route}: HTTP {error.code} ({error.reason}); route may still be pending or unavailable")
        except (OSError, urllib.error.URLError, UnicodeError, ValueError) as error:
            errors.append(f"{route}: unavailable or invalid ({type(error).__name__})")

    home = live_pages.get("/")
    local_stylesheets = set()
    local_scripts = set()
    for route, actual in live_pages.items():
        for reference in actual.links:
            parsed = urllib.parse.urlsplit(reference)
            # Only compare same-origin assets with the Pages artifact. Opt-in
            # MathJax and other approved third-party assets are intentionally
            # hosted outside this site and must not be looked up at Pages.
            if parsed.netloc and parsed.netloc.lower() != origin_parts.netloc.lower():
                continue
            if parsed.scheme and parsed.scheme.lower() != origin_parts.scheme.lower():
                continue
            if base_path and not (parsed.path == base_path or parsed.path.startswith(base_path + "/")):
                continue
            if parsed.path.endswith(".css"):
                local_stylesheets.add(reference)
            elif parsed.path.endswith(".js"):
                local_scripts.add(reference)

    if home is not None:
        for route in PRIMARY_ROUTES[1:6]:
            expected_path = base_path + route
            if not any(urllib.parse.urlsplit(url).path == expected_path for url in home.links):
                errors.append(f"Homepage navigation lacks {expected_path}")
        for asset in ("/assets/css/main.css", "/assets/js/main.min.js"):
            expected_path = base_path + asset
            matches = [url for url in home.links if urllib.parse.urlsplit(url).path == expected_path]
            if len(matches) != 1 or urllib.parse.parse_qs(urllib.parse.urlsplit(matches[0]).query).get("v") != [sha]:
                errors.append(f"{expected_path}: missing or incorrect deployment SHA")

    for reference in local_stylesheets | local_scripts:
        parsed = urllib.parse.urlsplit(reference)
        artifact_path = parsed.path[len(base_path):].lstrip("/") if base_path else parsed.path.lstrip("/")
        expected_file = root / artifact_path
        try:
            expected = expected_file.read_bytes()
            live = fetcher(deployed_url("/" + artifact_path) + ("?" + parsed.query if parsed.query else ""))
            if hashlib.sha256(live).digest() != hashlib.sha256(expected).digest():
                errors.append(f"{parsed.path}: bytes differ from artifact")
        except urllib.error.HTTPError as error:
            errors.append(f"{parsed.path}: HTTP {error.code}")
        except (OSError, urllib.error.URLError):
            errors.append(f"{parsed.path}: unavailable in artifact or deployment")

    pdf_files = sorted((root / "files").glob("*.pdf")) if (root / "files").exists() else []
    if not any(file.name == "cv.pdf" for file in pdf_files):
        errors.append("Artifact is missing files/cv.pdf")
    for file in pdf_files:
        route = "/files/" + urllib.parse.quote(file.name)
        try:
            live = fetcher(deployed_url(route))
            if hashlib.sha256(live).digest() != hashlib.sha256(file.read_bytes()).digest():
                errors.append(f"{file.name}: PDF bytes differ from artifact")
        except urllib.error.HTTPError as error:
            errors.append(f"{file.name}: HTTP {error.code}")
        except (OSError, urllib.error.URLError):
            errors.append(f"{file.name}: PDF unavailable")

    styleguide = base_path + "/__dev/style-guide/"
    try:
        fetcher(deployed_url("/__dev/style-guide/"))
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
    parsed_origin = urllib.parse.urlsplit(args.origin)
    if not re.fullmatch(r"[0-9a-f]{40}", args.sha):
        parser.error("SHA must be a full lowercase commit hash")
    if parsed_origin.scheme not in ("http", "https") or not parsed_origin.netloc or parsed_origin.query or parsed_origin.fragment:
        parser.error("origin must be an absolute HTTP(S) URL with no query or fragment")
    if not args.artifact.is_dir():
        parser.error("artifact must be an extracted site directory")
    for attempt in range(args.attempts):
        errors = verify(args.artifact, args.origin, args.sha)
        if not errors:
            print(f"Verified {len(PRIMARY_ROUTES)} primary pages, academic detail pages, redirects, SHA assets, PDFs and production fixture exclusion against artifact for {args.sha}.")
            return 0
        if attempt + 1 < args.attempts:
            time.sleep(15)
    print("Deployment verification failed or remains inconclusive:\n" + "\n".join(errors), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
