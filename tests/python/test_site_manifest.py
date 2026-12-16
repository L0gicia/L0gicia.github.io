import tempfile
import unittest
from pathlib import Path

from scripts.site_manifest import build_manifest, route_output_path, validate_site


class SourceManifestTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "_data").mkdir()
        (self.root / "_pages").mkdir()
        (self.root / "_academic_records").mkdir()
        (self.root / "_data/academic_sections.yml").write_text(
            "- id: publications\n  active: true\n  source: academic_records\n  presentation: publication-list\n  nav_order: 6\n"
            "- id: mathematical-notes\n  active: true\n  source: academic_records\n  presentation: long-form\n  nav_order: 7\n",
            encoding="utf-8",
        )
        (self.root / "_data/coursework.yml").write_text(
            "- category: Graduate Mathematics\n  level: graduate\n  status: planned\n  courses:\n"
            "    - code: EDUC 250B\n      name: Synthetic Course\n      term: Fall 2030\n"
            "- category: Undergraduate Mathematics\n  level: upper-division\n  status: completed\n  courses:\n"
            "    - name: Code-less Independent Study\n      term: Spring 2030\n"
            "    - name: Repeat with a new term\n      term: Fall 2030\n",
            encoding="utf-8",
        )
        pages = {
            "home.md": "title: Home\npermalink: /\n",
            "publications.md": "title: A Deliberately Long Publications Navigation Title\npermalink: /publications/\nsection_id: publications\n",
            "notes.md": "title: Mathematical Notes\npermalink: /mathematical-notes/\nsection_id: mathematical-notes\n",
        }
        for name, frontmatter in pages.items():
            (self.root / "_pages" / name).write_text(f"---\n{frontmatter}---\n", encoding="utf-8")
        (self.root / "_academic_records/record.md").write_text(
            "---\ntitle: Synthetic record\npermalink: /publications/work/\n"
            "section_ids: [publications, mathematical-notes]\nredirect_from: [/old-work/]\n---\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temporary.cleanup()

    def write_site(self, routes):
        site = self.root / "_site"
        site.mkdir(exist_ok=True)
        for route in routes:
            output = site / route_output_path(route)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text("<html></html>", encoding="utf-8")
        return site

    def test_future_sections_details_aliases_and_coursework_counts_derive_from_sources(self):
        manifest, errors = build_manifest(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(manifest["navigation_routes"], ["/publications/", "/mathematical-notes/"])
        self.assertEqual(manifest["coursework"], {
            "total": 3,
            "by_level": {"graduate": 1, "upper-division": 2},
            "by_status": {"planned": 1, "completed": 2},
            "cv_selected": [],
        })
        self.assertIn("/publications/work/", manifest["routes"])
        self.assertIn("/old-work/", manifest["redirect_routes"])
        self.assertEqual(validate_site(self.root, self.write_site(manifest["routes"]), manifest), [])

    def test_cv_manifest_resolves_per_course_status_and_configured_selection(self):
        (self.root / "_data/academic.yml").write_text(
            "cv:\n  coursework_mode: level_status\n  coursework_groups:\n"
            "    - status: ongoing\n      label: Graduate Mathematics\n      levels: [graduate]\n",
            encoding="utf-8",
        )
        path = self.root / "_data/coursework.yml"
        path.write_text(path.read_text().replace("      name: Synthetic Course\n      term: Fall 2030", "      name: Synthetic Course\n      term: Fall 2030\n      cv: true\n      status: ongoing"), encoding="utf-8")
        manifest, errors = build_manifest(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(manifest["coursework"]["cv_selected"], [{
            "code": "EDUC 250B", "name": "Synthetic Course", "term": "Fall 2030",
            "status": "ongoing", "level": "graduate", "primary_topic": "",
        }])

    def test_missing_and_unexpected_generated_routes_are_both_rejected(self):
        manifest, errors = build_manifest(self.root)
        self.assertEqual(errors, [])
        routes = [route for route in manifest["routes"] if route != "/publications/work/"]
        site = self.write_site(routes + ["/unregistered-page/"])
        result = validate_site(self.root, site, manifest)
        self.assertTrue(any("source route is missing" in error and "/publications/work/" in error for error in result), result)
        self.assertTrue(any("no canonical source or redirect" in error and "/unregistered-page/" in error for error in result), result)

    def test_duplicate_alias_or_duplicate_source_route_fails_manifest(self):
        (self.root / "_pages/alias-collision.md").write_text(
            "---\ntitle: Collision\npermalink: /old-work/\n---\n", encoding="utf-8")
        _, errors = build_manifest(self.root)
        self.assertTrue(any("conflicts" in error and "/old-work/" in error for error in errors), errors)

    def test_extensionless_redirects_match_plugin_html_output(self):
        (self.root / "_pages/home.md").write_text(
            "---\ntitle: Home\npermalink: /\nredirect_from: [/resume, /resume-json, /legacy/]\n---\n",
            encoding="utf-8",
        )
        manifest, errors = build_manifest(self.root)
        self.assertEqual(errors, [])
        self.assertIn("/resume.html", manifest["redirect_routes"])
        self.assertIn("/resume-json.html", manifest["redirect_routes"])
        self.assertIn("/legacy/", manifest["redirect_routes"])

    def test_tracked_generated_static_html_is_in_exact_route_inventory(self):
        (self.root / "talkmap").mkdir()
        (self.root / "talkmap/map.html").write_text("<!doctype html>", encoding="utf-8")
        manifest, errors = build_manifest(self.root)
        self.assertEqual(errors, [])
        self.assertIn("/talkmap/map.html", manifest["routes"])
        self.assertIn("/talkmap/map.html", manifest["static_routes"])


if __name__ == "__main__":
    unittest.main()
