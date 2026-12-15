import datetime as dt
import unittest
import urllib.error
from unittest.mock import Mock

from scripts.monthly_advisory import build_report, check_url, course_review, is_internal, profile_reviews, rotate_urls, site_origin, term_end_date
from scripts.summarize_maintenance import summarize
from pathlib import Path
from tempfile import TemporaryDirectory


class AdvisoryTests(unittest.TestCase):
    def test_url_rotation_covers_capped_urls_across_months(self):
        urls = [f"https://example.test/{index}" for index in range(7)]
        april = rotate_urls(urls, dt.date(2026, 4, 1), limit=3)
        may = rotate_urls(urls, dt.date(2026, 5, 1), limit=3)
        june = rotate_urls(urls, dt.date(2026, 6, 1), limit=3)
        july = rotate_urls(urls, dt.date(2026, 7, 1), limit=3)
        self.assertEqual(len(april), 3)
        self.assertEqual(set(april + may + june + july), set(urls))
        self.assertEqual(april, rotate_urls(urls, dt.date(2026, 4, 30), limit=3))

    def test_term_season_end_proxies_and_unknown_terms(self):
        self.assertEqual(term_end_date("Spring 2026"), dt.date(2026, 5, 31))
        self.assertEqual(term_end_date("Summer 2026"), dt.date(2026, 8, 31))
        self.assertEqual(term_end_date("Fall 2026"), dt.date(2026, 12, 31))
        self.assertIsNone(term_end_date("Winter Break 2026–2027"))

    def test_ongoing_and_planned_terms_respect_grace_and_year_boundaries(self):
        group = {"status": "ongoing"}
        course = {"term": "Fall 2026", "code": "MATH 1"}
        self.assertIsNone(course_review(course, group, dt.date(2027, 2, 28)))
        self.assertIn("possibly stale", course_review(course, group, dt.date(2027, 3, 2)))
        self.assertIsNone(course_review({"term": "Spring 2027"}, {"status": "planned"}, dt.date(2026, 12, 15)))
        self.assertIsNone(course_review({"term": "Summer 2026"}, {"status": "completed"}, dt.date(2027, 1, 1)))

    def test_ambiguous_term_is_manual_review_not_a_factual_error(self):
        result = course_review({"term": "Winter Break 2026–2027"}, {"status": "planned"}, dt.date(2027, 5, 1))
        self.assertIn("Manual review", result)
        self.assertIn("no date judgment", result)

    def test_profile_review_only_suggests_review_after_explicit_threshold(self):
        data = {"profile": {"cv_updated": "December 2026"}, "education": [{"institution": "Example", "details": "Expected May 2029"}]}
        self.assertEqual(profile_reviews(data, dt.date(2027, 6, 1)), [])
        results = profile_reviews(data, dt.date(2028, 7, 1))
        self.assertTrue(any("profile/CV freshness" in value for value in results))
        data["education"][0]["details"] = "Expected May 2027"
        self.assertTrue(any("expected completion date" in value for value in profile_reviews(data, dt.date(2027, 10, 1))))

    def test_internal_site_exclusion_uses_configured_origin_and_base_path(self):
        origin, base_path = site_origin({"url": "https://example.test", "baseurl": "/academic"})
        self.assertEqual(origin, "https://example.test")
        self.assertEqual(base_path, "/academic")
        self.assertTrue(is_internal("https://example.test/academic/page/", origin, base_path))
        self.assertFalse(is_internal("https://example.test/other/", origin, base_path))
        self.assertFalse(is_internal("https://external.test/", origin, base_path))

    def test_representative_report_scans_site_metadata_and_reports_skips(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "_data").mkdir()
            (root / "_pages").mkdir()
            (root / "_config.yml").write_text("url: https://example.test\nbaseurl: /site\n")
            (root / "_data/coursework.yml").write_text("- category: Test\n  status: ongoing\n  courses:\n    - code: TEST 1\n      term: Winter 2026\n")
            (root / "_data/academic.yml").write_text("profile:\n  cv_updated: December 2023\n")
            (root / "_data/comments").mkdir()
            (root / "_data/comments/old.yml").write_text("https://unpublished-comment-fixture.test/404")
            (root / "_pages/example.md").write_text("External https://outside.test/page and internal https://example.test/site/page")
            def opener(*args, **kwargs):
                return type("Response", (), {"status": 200, "__enter__": lambda self: self, "__exit__": lambda self, *exc: None})()
            report = build_report(root, dt.date(2026, 12, 15), opener=opener, sleep=lambda _: None, limit=1)
            self.assertIn("unrecognized/ambiguous term", report)
            self.assertIn("profile/CV freshness", report)
            self.assertIn("https://outside.test/page (source: _pages/example.md): reachable (HTTP 200)", report)
            self.assertIn("URLs skipped due to the cap: 0", report)
            report = build_report(root, dt.date(2026, 12, 15), opener=opener, sleep=lambda _: None, limit=0)
            self.assertIn("URLs skipped due to the cap: 1", report)

    def test_http_outcomes_are_distinguished(self):
        def opener_for(code):
            def opener(*args, **kwargs):
                raise urllib.error.HTTPError("https://example.test", code, "", {}, None)
            return opener
        self.assertIn("not found", check_url("https://example.test", opener_for(404), Mock()))
        self.assertIn("authentication", check_url("https://example.test", opener_for(403), Mock()))
        self.assertIn("rate limited", check_url("https://example.test", opener_for(429), Mock()))
        self.assertIn("transient", check_url("https://example.test", opener_for(503), Mock(), attempts=1))

    def test_maintenance_summary_distinguishes_findings_and_unavailable_tools(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "content.exit-code").write_text("1")
            (root / "content.txt").write_text("validation error")
            (root / "npm-audit.json").write_text('{"metadata":{"vulnerabilities":{"critical":0,"high":0,"moderate":2,"low":0,"info":0}}}')
            (root / "npm-outdated.json").write_text("{}")
            (root / "python-outdated.json").write_text("[]")
            output = "\n".join(summarize(root))
            self.assertIn("validation: failed", output)
            self.assertIn("2 moderate", output)
            self.assertIn("Bundler outdated-gem check: incomplete", output)
            self.assertIn("external-link advisory: incomplete", output)


if __name__ == "__main__":
    unittest.main()
