import tempfile
import unittest
from pathlib import Path

from scripts.validate_content_schema import Validator, load_yaml


class StrictContentSchemaTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "_data").mkdir()
        (self.root / "_pages").mkdir()
        (self.root / "_academic_records").mkdir()
        (self.root / "files").mkdir()
        (self.root / "files/synthetic.pdf").write_bytes(b"synthetic test resource")
        (self.root / "_data/academic_sections.yml").write_text(
            "- id: publications\n  active: true\n  source: academic_records\n  presentation: publication-list\n  nav_order: 6\n  home: false\n",
            encoding="utf-8",
        )
        (self.root / "_data/coursework.yml").write_text(
            "- category: Graduate Mathematics\n  level: graduate\n  status: planned\n  courses:\n"
            "    - code: EDUC 250B\n      name: Synthetic Future Course\n      term: Fall 2030\n"
            "      cv: true\n      primary_mathematical_topic: Algebra and Number Theory\n      mathematical_topics: [Logic, Analysis]\n",
            encoding="utf-8",
        )
        (self.root / "_data/academic.yml").write_text("profile: {}\n", encoding="utf-8")
        (self.root / "_pages/publications.md").write_text(
            "---\ntitle: Synthetic Publications\nlayout: academic-collection\n"
            "permalink: /publications/\nsection_id: publications\n"
            "author_profile: true\n---\n",
            encoding="utf-8",
        )
        (self.root / "_academic_records/synthetic.md").write_text(
            "---\ntitle: Synthetic Research Record\ncollection: academic_records\n"
            "permalink: /publications/synthetic/\nsection_ids: [publications]\n"
            "record_type: Research Project\ndate: 2030-02-03\nstatus: completed\n"
            "summary: Isolated schema fixture.\nresources:\n  - label: Download synthetic PDF\n"
            "    url: /files/synthetic.pdf\n    primary: true\n"
            "work_id: synthetic-work\nlifecycle:\n  - stage: project\n    status: completed\n"
            "  - stage: publication\n    date: 2030-02-03\n    venue: Synthetic venue\n---\nSynthetic body.\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temporary.cleanup()

    def errors(self):
        return Validator(self.root).validate()

    def test_future_course_code_topics_and_lifecycle_are_supported(self):
        self.assertEqual(self.errors(), [])

    def test_duplicate_yaml_keys_are_rejected_at_nested_levels(self):
        with self.assertRaisesRegex(Exception, "duplicate key 'status'"):
            load_yaml("course:\n  status: planned\n  nested:\n    status: completed\n    status: ongoing\n")

    def test_course_unknown_field_and_unsupported_status_are_actionable(self):
        path = self.root / "_data/coursework.yml"
        text = path.read_text(encoding="utf-8").replace("      cv: true", "      status: invalid\n      mathematical_topic: Logic\n      cv: true")
        path.write_text(text, encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("status must be planned, ongoing, or completed" in error for error in errors), errors)
        self.assertTrue(any("unknown field 'mathematical_topic'" in error for error in errors), errors)

    def test_instructor_biography_display_requires_boolean_approval_flag(self):
        path = self.root / "_data/coursework.yml"
        path.write_text(path.read_text(encoding="utf-8").replace("      cv: true", "      cv: true\n      instructor_bio: Synthetic biography\n      show_instructor_bio: \"true\""), encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("show_instructor_bio must be true or false" in error for error in errors), errors)

    def test_invalid_status_level_flags_and_topics_fail_with_paths(self):
        path = self.root / "_data/coursework.yml"
        text = path.read_text(encoding="utf-8").replace("level: graduate", "level: doctoral")
        text = text.replace("cv: true", "cv: \"true\"")
        text = text.replace("[Logic, Analysis]", "[Logic, Logic, Unsupported]")
        path.write_text(text, encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("unsupported level 'doctoral'" in error for error in errors), errors)
        self.assertTrue(any("cv must be true or false" in error for error in errors), errors)
        self.assertTrue(any("mathematical_topics must be" in error for error in errors), errors)

    def test_unapproved_primary_topic_and_duplicate_primary_association_fail(self):
        path = self.root / "_data/coursework.yml"
        text = path.read_text(encoding="utf-8").replace("primary_mathematical_topic: Algebra and Number Theory", "primary_mathematical_topic: Unsupported")
        path.write_text(text, encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("primary_mathematical_topic must be an explicitly approved value" in error for error in errors), errors)
        path.write_text(path.read_text(encoding="utf-8").replace("primary_mathematical_topic: Unsupported", "primary_mathematical_topic: Logic"), encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("must not be repeated in secondary mathematical_topics" in error for error in errors), errors)

    def test_missing_active_page_duplicate_section_and_alias_shape_are_rejected(self):
        section_file = self.root / "_data/academic_sections.yml"
        section_file.write_text(
            "- id: publications\n  active: true\n  source: academic_records\n  presentation: publication-list\n  nav_order: 6\n"
            "- id: publications\n  active: true\n  source: academic_records\n  presentation: publication-list\n  nav_order: 6\n",
            encoding="utf-8",
        )
        page_file = self.root / "_pages/publications.md"
        page_file.write_text(page_file.read_text(encoding="utf-8").replace("section_id: publications", "redirect_from: /old/"), encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("duplicate section id" in error for error in errors), errors)
        self.assertTrue(any("exactly one page" in error for error in errors), errors)
        self.assertTrue(any("redirect_from must be a list" in error for error in errors), errors)

    def test_bad_lifecycle_and_traversing_or_missing_resources_fail(self):
        path = self.root / "_academic_records/synthetic.md"
        text = path.read_text(encoding="utf-8").replace("stage: publication", "stage: draft")
        text = text.replace("/files/synthetic.pdf", "/files/../../private.pdf")
        path.write_text(text, encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("stage must be project, preprint, or publication" in error for error in errors), errors)
        self.assertTrue(any("escapes the repository" in error for error in errors), errors)

    def test_unknown_record_metadata_and_inactive_section_are_rejected(self):
        path = self.root / "_academic_records/synthetic.md"
        text = path.read_text(encoding="utf-8").replace("work_id: synthetic-work", "work_id: synthetic-work\nmathematcal: true")
        path.write_text(text.replace("section_ids: [publications]", "section_ids: [mathematical-notes]"), encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("unknown field 'mathematcal'" in error for error in errors), errors)
        self.assertTrue(any("must reference an active registry section" in error for error in errors), errors)

    def test_coursework_cross_reference_requires_code_and_term_together(self):
        path = self.root / "_academic_records/synthetic.md"
        path.write_text(path.read_text(encoding="utf-8").replace(
            "work_id: synthetic-work", "work_id: synthetic-work\ncoursework_code: EDUC 250B"
        ), encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("coursework_code and coursework_term must be provided together" in error for error in errors), errors)

        path.write_text(path.read_text(encoding="utf-8").replace(
            "coursework_code: EDUC 250B", "coursework_code: EDUC 250B\ncoursework_term: Fall 2030"
        ), encoding="utf-8")
        self.assertEqual(self.errors(), [])


if __name__ == "__main__":
    unittest.main()
