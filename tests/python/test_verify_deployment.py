import tempfile
import urllib.error
import urllib.parse
import unittest
from pathlib import Path

from scripts.verify_deployment import PRIMARY_ROUTES, verify


SHA = "a" * 40
BASE = "/repo"
ORIGIN = "https://example.test/repo/"


def html_page(canonical, body, extra=""):
    return (f'<html><head><link rel="canonical" href="https://example.test/repo{canonical}">{extra}'
            f'<link rel="stylesheet" href="/repo/assets/css/main.css?v={SHA}">'
            f'<script src="/repo/assets/js/main.min.js?v={SHA}"></script></head><body>{body}</body></html>').encode()


class Fixture:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for route in PRIMARY_ROUTES:
            output = self.root / (route.lstrip("/") + ("index.html" if route.endswith("/") else ""))
            output.parent.mkdir(parents=True, exist_ok=True)
            links = "".join(f'<a href="/repo{target}">{target}</a>' for target in PRIMARY_ROUTES[1:6]) if route == "/" else ""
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
        css.write_bytes(b"css")
        js.write_bytes(b"javascript")
        pdf = self.root / "files/cv.pdf"
        pdf.parent.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(b"pdf bytes")
        self.live = {}
        for file in self.root.rglob("*.html"):
            route = "/" + file.relative_to(self.root).as_posix()
            if route.endswith("/index.html"):
                route = route[:-len("index.html")]
            self.live[BASE + route] = file.read_bytes()
        self.live[BASE + "/assets/css/main.css"] = b"css"
        self.live[BASE + "/assets/js/main.min.js"] = b"javascript"
        self.live[BASE + "/files/cv.pdf"] = b"pdf bytes"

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

    def test_same_run_html_routes_assets_alias_and_pdf_pass_with_base_path(self):
        self.assertEqual([], verify(self.fixture.root, ORIGIN, SHA, self.fixture.fetch))

    def test_altered_academic_html_fails_exact_artifact_comparison(self):
        self.fixture.live[BASE + "/portfolio/record/"] = b"stale content"
        self.assertTrue(any("deployed HTML bytes differ" in value for value in verify(self.fixture.root, ORIGIN, SHA, self.fixture.fetch)))

    def test_incorrect_sha_fails(self):
        self.assertTrue(any("incorrect deployment SHA" in value for value in verify(self.fixture.root, ORIGIN, "b" * 40, self.fixture.fetch)))

    def test_mismatched_asset_and_pdf_fail(self):
        self.fixture.live[BASE + "/assets/css/main.css"] = b"stale css"
        self.fixture.live[BASE + "/files/cv.pdf"] = b"stale pdf"
        errors = verify(self.fixture.root, ORIGIN, SHA, self.fixture.fetch)
        self.assertTrue(any("main.css: bytes differ" in value for value in errors))
        self.assertTrue(any("cv.pdf: PDF bytes differ" in value for value in errors))

    def test_missing_asset_fails(self):
        del self.fixture.live[BASE + "/assets/js/main.min.js"]
        errors = verify(self.fixture.root, ORIGIN, SHA, self.fixture.fetch)
        self.assertTrue(any("main.min.js: HTTP 404" in value for value in errors))

    def test_external_script_is_not_required_from_pages_artifact(self):
        home = self.fixture.root / "index.html"
        data = home.read_text().replace(
            "</head>", '<script src="https://cdn.jsdelivr.net/npm/mathjax@4.0.0/tex-mml-chtml.js"></script></head>')
        home.write_text(data)
        live_path = BASE + "/"
        self.fixture.live[live_path] = data.encode()
        errors = verify(self.fixture.root, ORIGIN, SHA, self.fixture.fetch)
        self.assertFalse(any("mathjax" in error.lower() for error in errors))

    def test_missing_pdf_and_public_development_fixture_fail(self):
        (self.fixture.root / "files/cv.pdf").unlink()
        self.fixture.dev_fixture = True
        errors = verify(self.fixture.root, ORIGIN, SHA, self.fixture.fetch)
        self.assertTrue(any("missing files/cv.pdf" in value for value in errors))
        self.assertTrue(any("Development styleguide is publicly reachable" in value for value in errors))


if __name__ == "__main__":
    unittest.main()
