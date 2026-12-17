import unittest

from scripts.generate_cv import courses_by_subject, courses_for, cv_course_text, display_course_code, display_course_term, render_coursework


def fixture():
    return [
        {"level": "graduate", "status": "planned", "courses": [
            {"code": "MATH 501", "name": "Graduate Algebra", "term": "Fall 2030", "cv": True, "primary_mathematical_topic": "Algebra and Number Theory", "mathematical_topics": ["Logic", "Analysis"]},
        ]},
        {"level": "upper-division", "status": "planned", "courses": [
            {"code": "MATH 120", "name": "Topic Course", "term": "Spring 2031", "cv": True, "status": "ongoing", "primary_mathematical_topic": "Analysis"},
            {"code": "MATH 120", "name": "Topic Course", "term": "Fall 2031", "cv": True, "status": "completed", "primary_mathematical_topic": "Analysis"},
        ]},
    ]


class CourseworkCVContractTests(unittest.TestCase):
    def test_one_record_moves_through_planned_ongoing_completed(self):
        course = {"code": "MATH 700", "name": "Lifecycle fixture", "term": "Spring 2030", "cv": True}
        data = [{"level": "graduate", "status": "planned", "courses": [course]}]
        groups = [{"status": status, "label": "Graduate Mathematics", "levels": ["graduate"]}
                  for status in ("planned", "ongoing", "completed")]
        for status, term in (("planned", "Spring 2030"), ("ongoing", "Spring 2030"), ("completed", "Spring 2030")):
            course["status"], course["term"] = status, term
            selected = [item for group in groups for item in courses_for(group, data)]
            self.assertEqual([(item["code"], item["_status"], item["term"]) for item in selected], [("MATH 700", status, term)])

    def test_status_term_and_selection_follow_each_course_record(self):
        records = fixture()
        groups = [{"status": "planned", "label": "Mathematics", "levels": ["graduate", "upper-division"]},
                  {"status": "ongoing", "label": "Mathematics", "levels": ["graduate", "upper-division"]},
                  {"status": "completed", "label": "Mathematics", "levels": ["graduate", "upper-division"]}]
        self.assertEqual([c["code"] for c in courses_for(groups[0], records)], ["MATH 501"])
        self.assertEqual([c["term"] for c in courses_for(groups[1], records)], ["Spring 2031"])
        self.assertEqual([c["term"] for c in courses_for(groups[2], records)], ["Fall 2031"])
        rendered = render_coursework({"cv": {"coursework_groups": groups}}, records, lambda url, label: label, "https://example.test")
        self.assertIn(r"\section{Selected Mathematics Coursework}", rendered)
        for expected in (r"\textbf{501}: Graduate Algebra (FA \textquoteright{}30)",
                         r"\textbf{120}: Topic Course (SP \textquoteright{}31)",
                         r"\textbf{120}: Topic Course (FA \textquoteright{}31)", "Ongoing", "Completed"):
            self.assertIn(expected, rendered)
        self.assertNotIn("MATH 501", rendered)
        self.assertNotIn("MATH 120", rendered)
        self.assertNotIn("; planned]", rendered)
        self.assertNotIn("; ongoing]", rendered)
        self.assertNotIn("; completed]", rendered)
        self.assertEqual(rendered.count(r"\textbf{120}"), 2, "same-code retakes in separate terms must both appear")

    def test_pdf_course_terms_use_compact_display_only(self):
        self.assertEqual(display_course_term("Fall 2026"), "FA ’26")
        self.assertEqual(display_course_term("Spring 2027"), "SP ’27")
        self.assertEqual(display_course_term("Summer 2026"), "Su ’26")
        self.assertEqual(display_course_term("Winter Break 2026–2027"), "Winter Break 2026–2027")

    def test_pdf_course_codes_drop_only_the_common_math_prefix(self):
        self.assertEqual(display_course_code("MATH H113"), "H113")
        self.assertEqual(display_course_code("MATH 125A"), "125A")
        self.assertEqual(display_course_code("MATH H185"), "H185")
        self.assertEqual(display_course_code("H113"), "H113")

    def test_pdf_course_item_uses_short_code_colon_title_and_parenthesized_term(self):
        rendered = cv_course_text({
            "code": "MATH H113",
            "name": "Honors Introduction to Abstract Algebra",
            "term": "Fall 2026",
            "_status": "completed",
        }, include_status=False)
        self.assertEqual(rendered, r"\textbf{H113}: Honors Introduction to Abstract Algebra (FA \textquoteright{}26)")
        self.assertNotIn("MATH H113", rendered)
        self.assertNotIn("[FA", rendered)

    def test_subject_mode_is_primary_only_graduate_first_and_keeps_secondary_tags(self):
        records = fixture()
        records[1]["courses"].append({"code": "MATH 121", "name": "Unclassified", "term": "Fall 2032", "cv": True})
        mode = {"enabled": True, "level_order": ["graduate", "upper-division"], "subjects": [
            {"topic": "Algebra and Number Theory", "label": "Algebra and Number Theory"},
            {"topic": "Logic", "label": "Mathematical Logic"},
            {"topic": "Analysis", "label": "Analysis"},
        ]}
        groups, unassigned = courses_by_subject(mode, records)
        self.assertEqual([c["code"] for c in groups[0][1]], ["MATH 501"])
        self.assertEqual([c["code"] for c in groups[2][1]], ["MATH 120", "MATH 120"])
        self.assertEqual([c["code"] for c in unassigned], ["MATH 121"])
        rendered = render_coursework({"cv": {"coursework_mode": "subject", "coursework_subject_mode": mode}}, records, lambda url, label: label, "https://example.test")
        self.assertEqual(rendered.count(r"\textbf{501}"), 1)
        self.assertIn("also associated with Logic, Analysis", rendered)
        self.assertIn("Topic not assigned; review required", rendered)
        self.assertIn(r"\textbf{501}: Graduate Algebra (FA \textquoteright{}30) [planned]", rendered, "subject mode keeps the item status because its heading is not a status")


if __name__ == "__main__":
    unittest.main()
