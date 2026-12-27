#!/usr/bin/env python3
"""Compare deployed primary/detail/redirect HTML and assets to a Pages artifact."""
import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import re
from html.parser import HTMLParser
from pathlib import Path

try:
    from .site_routes import html_routes, route_output_path
except ImportError:
    from site_routes import html_routes, route_output_path


REQUIRED_CORE_ROUTES = ("/", "/portfolio/", "/talks/", "/teaching/", "/coursework/", "/cv/", "/terms/")
ASSET_SUFFIXES = {".css", ".js", ".pdf", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2", ".ttf", ".otf", ".mp4", ".webm"}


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
        if tag in ("a", "link", "script", "img", "source", "iframe", "video", "audio", "object"):
            url = data.get("src") if tag in ("script", "img", "source", "iframe", "video", "audio") else data.get("href")
            url = url or data.get("data") or data.get("poster")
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


def verify(root: Path, origin: str, sha: str, fetcher=fetch, source_root: Path | None = None, source_manifest: dict | None = None, pdf_integrity_manifest: dict | None = None):
    errors = []
    if source_manifest is None:
        try:
            from .site_manifest import build_manifest
        except ImportError:
            from site_manifest import build_manifest
        manifest, manifest_errors = build_manifest(source_root or Path(__file__).resolve().parents[1])
        errors.extend(f"Source inventory: {error}" for error in manifest_errors)
    else:
        manifest = source_manifest
    origin_parts = urllib.parse.urlsplit(origin)
    base_path = origin_parts.path.rstrip("/")
    site_origin = urllib.parse.urlunsplit((origin_parts.scheme, origin_parts.netloc, "", "", ""))

    def deployed_url(route):
        return site_origin + base_path + (route if route.startswith("/") else "/" + route)

    routes = list(manifest.get("routes", []))
    static_routes = set(manifest.get("static_routes", []))
    for route in REQUIRED_CORE_ROUTES:
        if route not in routes:
            errors.append(f"Required public route is absent from canonical sources: {route}")
            routes.append(route)
    artifact_routes = html_routes(root)
    for route in sorted(set(routes) - artifact_routes):
        errors.append(f"{route}: source route is missing from artifact")
    for route in sorted(artifact_routes - set(routes)):
        errors.append(f"{route}: unexpected generated HTML route has no source or redirect")

    live_pages = {}
    for route in routes:
        file = root / route_output_path(route)
        try:
            expected_bytes = file.read_bytes()
            actual_bytes = fetcher(deployed_url(route))
            expected = parse(expected_bytes)
            actual = parse(actual_bytes)
            # Only explicitly inventoried tracked static HTML may omit its
            # canonical link. Academic pages and redirect aliases must have
            # one, and metadata must match for every route.
            if route in static_routes:
                if expected.canonical != actual.canonical:
                    errors.append(f"{route}: canonical target differs from artifact")
            elif not expected.canonical or expected.canonical != actual.canonical:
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
    for route in ("/", "/cv/"):
        page = live_pages.get(route)
        if page is not None and not any(urllib.parse.urlsplit(link).path == base_path + "/files/cv.pdf" for link in page.links):
            errors.append(f"{route}: public CV download does not target /files/cv.pdf")
    local_assets = set()

    def collect_asset(reference, source_url):
        resolved = urllib.parse.urljoin(source_url, reference)
        parsed = urllib.parse.urlsplit(resolved)
        # Only compare same-origin assets with the Pages artifact. Opt-in
        # MathJax and other approved third-party assets are intentionally
        # hosted outside this site and must not be looked up at Pages.
        if parsed.netloc and parsed.netloc.lower() != origin_parts.netloc.lower():
            return
        if parsed.scheme and parsed.scheme.lower() != origin_parts.scheme.lower():
            return
        if base_path and not (parsed.path == base_path or parsed.path.startswith(base_path + "/")):
            errors.append(f"First-party reference is outside the configured base path: {reference}")
            return
        suffix = Path(urllib.parse.unquote(parsed.path)).suffix.lower()
        if suffix in ASSET_SUFFIXES - {".pdf"}:
            local_assets.add((parsed.path, parsed.query))

    for route, actual in live_pages.items():
        for reference in actual.links:
            collect_asset(reference, deployed_url(route))

    # Check first-party assets referenced by local stylesheets too (for example,
    # bundled fonts and SVG backgrounds) without crawling unrelated site files.
    for asset_path, asset_query in list(local_assets):
        if Path(urllib.parse.unquote(asset_path)).suffix.lower() != ".css":
            continue
        artifact_path = urllib.parse.unquote(asset_path[len(base_path):].lstrip("/")) if base_path else urllib.parse.unquote(asset_path.lstrip("/"))
        css_file = (root / artifact_path).resolve()
        try:
            css_file.relative_to(root.resolve())
            css_text = css_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError, ValueError):
            continue
        css_url = site_origin + asset_path + ("?" + asset_query if asset_query else "")
        for match in re.finditer(r"url\(\s*(['\"]?)(.*?)\1\s*\)", css_text, re.I):
            collect_asset(match.group(2).strip(), css_url)

    if home is not None:
        for route in manifest.get("navigation_routes", []):
            expected_path = base_path + route
            if not any(urllib.parse.urlsplit(url).path == expected_path for url in home.links):
                errors.append(f"Homepage navigation lacks {expected_path}")
        for asset in ("/assets/css/main.css", "/assets/js/main.min.js"):
            expected_path = base_path + asset
            matches = [url for url in home.links if urllib.parse.urlsplit(url).path == expected_path]
            if len(matches) != 1 or urllib.parse.parse_qs(urllib.parse.urlsplit(matches[0]).query).get("v") != [sha]:
                errors.append(f"{expected_path}: missing or incorrect deployment SHA")

    for asset_path, asset_query in local_assets:
        artifact_path = urllib.parse.unquote(asset_path[len(base_path):].lstrip("/")) if base_path else urllib.parse.unquote(asset_path.lstrip("/"))
        expected_file = (root / artifact_path).resolve()
        try:
            expected_file.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{asset_path}: asset path escapes the deployment artifact")
            continue
        try:
            expected = expected_file.read_bytes()
            live = fetcher(deployed_url("/" + artifact_path) + ("?" + asset_query if asset_query else ""))
            if hashlib.sha256(live).digest() != hashlib.sha256(expected).digest():
                errors.append(f"{asset_path}: bytes differ from artifact")
        except urllib.error.HTTPError as error:
            errors.append(f"{asset_path}: HTTP {error.code}")
        except (OSError, urllib.error.URLError):
            errors.append(f"{asset_path}: unavailable in artifact or deployment")

    pdf_files = sorted((root / "files").rglob("*.pdf")) if (root / "files").exists() else []
    try:
        integrity = pdf_integrity_manifest or json.loads((Path(__file__).resolve().parents[1] / "scripts/pdf-integrity.json").read_text(encoding="utf-8"))
        expected_source_pdfs = set(integrity.get("files", {}))
        generated_pdfs = set(integrity.get("generated", ["cv.pdf"]))
        actual_source_pdfs = {file.relative_to(root / "files").as_posix() for file in pdf_files if file.relative_to(root / "files").as_posix() not in generated_pdfs}
        for relative in sorted(expected_source_pdfs - actual_source_pdfs):
            errors.append(f"Artifact is missing protected source PDF files/{relative}")
        for relative in sorted(actual_source_pdfs - expected_source_pdfs):
            errors.append(f"Artifact includes unreviewed source PDF files/{relative}")
        for relative, expected_hash in integrity.get("files", {}).items():
            source_file = root / "files" / relative
            if source_file.is_file() and hashlib.sha256(source_file.read_bytes()).hexdigest() != expected_hash:
                errors.append(f"Artifact protected source PDF hash differs from integrity manifest: files/{relative}")
    except (OSError, ValueError, TypeError) as error:
        errors.append(f"PDF integrity manifest is unavailable or invalid ({type(error).__name__})")
    if not any(file.name == "cv.pdf" for file in pdf_files):
        errors.append("Artifact is missing files/cv.pdf")
    for file in pdf_files:
        route = "/files/" + urllib.parse.quote(file.relative_to(root / "files").as_posix(), safe="/")
        try:
            live = fetcher(deployed_url(route))
            if hashlib.sha256(live).digest() != hashlib.sha256(file.read_bytes()).digest():
                errors.append(f"{file.relative_to(root).as_posix()}: PDF bytes differ from artifact")
        except urllib.error.HTTPError as error:
            errors.append(f"{file.relative_to(root).as_posix()}: HTTP {error.code}")
        except (OSError, urllib.error.URLError):
            errors.append(f"{file.relative_to(root).as_posix()}: PDF unavailable")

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
    parser.add_argument("--manifest", type=Path, help="Source-derived route manifest from the same build")
    parser.add_argument("--attempts", type=int, default=5, choices=range(1, 6))
    args = parser.parse_args()
    parsed_origin = urllib.parse.urlsplit(args.origin)
    if not re.fullmatch(r"[0-9a-f]{40}", args.sha):
        parser.error("SHA must be a full lowercase commit hash")
    if parsed_origin.scheme not in ("http", "https") or not parsed_origin.netloc or parsed_origin.query or parsed_origin.fragment:
        parser.error("origin must be an absolute HTTP(S) URL with no query or fragment")
    if not args.artifact.is_dir():
        parser.error("artifact must be an extracted site directory")
    manifest = None
    if args.manifest:
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            parser.error(f"could not read source route manifest: {error}")
        if (not isinstance(manifest, dict) or not isinstance(manifest.get("routes"), list)
                or not isinstance(manifest.get("navigation_routes"), list)
                or not isinstance(manifest.get("static_routes"), list)):
            parser.error("source route manifest has an invalid shape")
    for attempt in range(args.attempts):
        errors = verify(args.artifact, args.origin, args.sha, source_manifest=manifest)
        if not errors:
            print(f"Verified {len(manifest['routes']) if manifest else 'source-derived'} routes, navigation, HTML, first-party assets, PDFs and production fixture exclusion against artifact for {args.sha}.")
            return 0
        if attempt + 1 < args.attempts:
            time.sleep(15)
    print("Deployment verification failed or remains inconclusive:\n" + "\n".join(errors), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
