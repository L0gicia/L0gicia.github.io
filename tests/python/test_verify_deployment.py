import tempfile
import urllib.error
import urllib.parse
import unittest
import hashlib
from pathlib import Path

from scripts.verify_deployment import verify


SHA = "a" * 40
BASE = "/repo"
ORIGIN = "https://example.test/repo/"
FIXTURE_ROUTES = ("/", "/portfolio/", "/talks/", "/teaching/", "/coursework/", "/cv/", "/terms/")


def html_page(canonical, body, extra=""):
    return (f'<html><head><link rel="canonical" href="https://example.test/repo{canonical}">{extra}'
            f'<link rel="stylesheet" href="/repo/assets/css/main.css?v={SHA}">'
            f'<script src="/repo/assets/js/main.min.js?v={SHA}"></script></head><body>{body}</body></html>').encode()


class Fixture:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest = {
            "routes": [*FIXTURE_ROUTES, "/portfolio/record/", "/old/"],
            "navigation_routes": list(FIXTURE_ROUTES[1:6]),
            "static_routes": [],
        }
        for route in FIXTURE_ROUTES:
            output = self.root / (route.lstrip("/") + ("index.html" if route.endswith("/") else ""))
            output.parent.mkdir(parents=True, exist_ok=True)
            links = "".join(f'<a href="/repo{target}">{target}</a>' for target in FIXTURE_ROUTES[1:6]) if route == "/" else ""
            if route in ("/", "/cv/"):
                links += '<a href="/repo/files/cv.pdf">Download PDF CV</a>'
            if route == "/":
                links += '<img src="/repo/assets/image.png">'
            output.write_bytes(html_page(route, f"content {route}{links}"))
        detail = self.root / "portfolio/record/index.html"
        detail.parent.mkdir(parents=True, exist_ok=True)
        detail.write_bytes(html_page("/portfolio/record/", "academic record"))
        alias = self.root / "old/index.html"
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.write_bytes(html_page("/portfolio/record/", "redirect", '<meta http-equiv="refresh" content="0; url=https://example.test/repo/portfolio/record/">'))
        css = self.root / "assets/css/main.css"
        js = self.root / "assets/js/main.min.js"
        css.parent.mkdir(parents=True, exist_ok=True)
        js.parent.mkdir(parents=True, exist_ok=True)
        css.write_text("body { background-image: url('../fonts/site.woff2'); }")
        js.write_bytes(b"javascript")
        image = self.root / "assets/image.png"
        image.write_bytes(b"image bytes")
        font = self.root / "assets/fonts/site.woff2"
        font.parent.mkdir(parents=True, exist_ok=True)
        font.write_bytes(b"font bytes")
        pdf = self.root / "files/cv.pdf"
        pdf.parent.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(b"pdf bytes")
        nested_pdf = self.root / "files/archive/extra.pdf"
        nested_pdf.parent.mkdir(parents=True, exist_ok=True)
        nested_pdf.write_bytes(b"nested pdf bytes")
        self.live = {}
        for file in self.root.rglob("*.html"):
            route = "/" + file.relative_to(self.root).as_posix()
            if route.endswith("/index.html"):
                route = route[:-len("index.html")]
            self.live[BASE + route] = file.read_bytes()
        self.live[BASE + "/assets/css/main.css"] = (self.root / "assets/css/main.css").read_bytes()
        self.live[BASE + "/assets/js/main.min.js"] = b"javascript"
        self.live[BASE + "/assets/image.png"] = b"image bytes"
        self.live[BASE + "/assets/fonts/site.woff2"] = b"font bytes"
        self.live[BASE + "/files/cv.pdf"] = b"pdf bytes"
        self.live[BASE + "/files/archive/extra.pdf"] = b"nested pdf bytes"

    def fetch(self, url):
        path = urllib.parse.urlsplit(url).path
        if path == BASE + "/__dev/style-guide/":
            if self.dev_fixture:
                return b"public fixture"
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        if path not in self.live:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return self.live[path]

    dev_fixture = False

    def close(self):
        self.temp.cleanup()


class DeploymentVerificationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Fixture()

    def tearDown(self):
        self.fixture.close()

    def verify_fixture(self, sha=SHA):
        return verify(self.fixture.root, ORIGIN, sha, self.fixture.fetch, source_manifest=self.fixture.manifest, pdf_integrity_manifest={"files": {"archive/extra.pdf": hashlib.sha256(b"nested pdf bytes").hexdigest()}, "generated": ["cv.pdf"]})

    def test_same_run_html_routes_assets_alias_and_pdf_pass_with_base_path(self):
        self.assertEqual([], self.verify_fixture())

    def test_static_html_without_canonical_metadata_is_still_compared_exactly(self):
        self.fixture.manifest["routes"].append("/talkmap/map.html")
        self.fixture.manifest["static_routes"].append("/talkmap/map.html")
        static = self.fixture.root / "talkmap/map.html"
        static.parent.mkdir(parents=True)
        static.write_bytes(b"<html><head><title>static map</title></head><body>map</body></html>")
        self.fixture.live[BASE + "/talkmap/map.html"] = static.read_bytes()
        self.assertEqual([], self.verify_fixture())
        self.fixture.live[BASE + "/talkmap/map.html"] += b"stale"
        self.assertTrue(any("deployed HTML bytes differ" in value for value in self.verify_fixture()))

    def test_canonical_metadata_mismatch_on_static_html_fails(self):
        self.fixture.manifest["routes"].append("/talkmap/map.html")
        self.fixture.manifest["static_routes"].append("/talkmap/map.html")
        static = self.fixture.root / "talkmap/map.html"
        static.parent.mkdir(parents=True)
        static.write_bytes(b"<html><head><title>static map</title></head><body>map</body></html>")
        self.fixture.live[BASE + "/talkmap/map.html"] = b'<html><head><link rel="canonical" href="https://example.test/repo/talkmap/map.html"></head><body>map</body></html>'
        errors = self.verify_fixture()
        self.assertTrue(any("canonical target differs" in value for value in errors), errors)

    def test_ordinary_page_without_canonical_metadata_fails(self):
        home = self.fixture.root / "index.html"
        data = home.read_text().replace(
            f'<link rel="canonical" href="https://example.test/repo/">', "")
        home.write_text(data)
        self.fixture.live[BASE + "/"] = data.encode()
        errors = self.verify_fixture()
        self.assertTrue(any("/: canonical target differs" in value for value in errors), errors)

    def test_altered_academic_html_fails_exact_artifact_comparison(self):
        self.fixture.live[BASE + "/portfolio/record/"] = b"stale content"
        self.assertTrue(any("deployed HTML bytes differ" in value for value in self.verify_fixture()))

    def test_incorrect_sha_fails(self):
        self.assertTrue(any("incorrect deployment SHA" in value for value in self.verify_fixture("b" * 40)))

    def test_mismatched_asset_and_pdf_fail(self):
        self.fixture.live[BASE + "/assets/css/main.css"] = b"stale css"
        self.fixture.live[BASE + "/files/cv.pdf"] = b"stale pdf"
        errors = self.verify_fixture()
        self.assertTrue(any("main.css: bytes differ" in value for value in errors))
        self.assertTrue(any("cv.pdf: PDF bytes differ" in value for value in errors))

    def test_public_cv_download_must_target_generated_cv_pdf(self):
        route = BASE + "/cv/"
        self.fixture.live[route] = self.fixture.live[route].replace(b'href="/repo/files/cv.pdf"', b'href="/repo/files/archive/extra.pdf"')
        errors = self.verify_fixture()
        self.assertTrue(any("/cv/: public CV download does not target /files/cv.pdf" in value for value in errors), errors)

    def test_missing_asset_fails(self):
        del self.fixture.live[BASE + "/assets/js/main.min.js"]
        errors = self.verify_fixture()
        self.assertTrue(any("main.min.js: HTTP 404" in value for value in errors))

    def test_css_font_and_image_assets_are_verified(self):
        del self.fixture.live[BASE + "/assets/fonts/site.woff2"]
        self.fixture.live[BASE + "/assets/image.png"] = b"stale image"
        errors = self.verify_fixture()
        self.assertTrue(any("site.woff2: HTTP 404" in value for value in errors))
        self.assertTrue(any("image.png: bytes differ" in value for value in errors))

    def test_external_script_is_not_required_from_pages_artifact(self):
        home = self.fixture.root / "index.html"
        data = home.read_text().replace(
            "</head>", '<script src="https://cdn.jsdelivr.net/npm/mathjax@4.0.0/tex-mml-chtml.js"></script></head>')
        home.write_text(data)
        live_path = BASE + "/"
        self.fixture.live[live_path] = data.encode()
        errors = self.verify_fixture()
        self.assertFalse(any("mathjax" in error.lower() for error in errors))

    def test_missing_pdf_and_public_development_fixture_fail(self):
        (self.fixture.root / "files/cv.pdf").unlink()
        self.fixture.dev_fixture = True
        errors = self.verify_fixture()
        self.assertTrue(any("missing files/cv.pdf" in value for value in errors))
        self.assertTrue(any("Development styleguide is publicly reachable" in value for value in errors))


if __name__ == "__main__":
    unittest.main()
