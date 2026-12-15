import unittest

from scripts.future_content_scenarios import FUTURE_GROWTH_BROWSER_TESTS, verify_future_growth_browser_report


def valid_report():
    specs = []
    for title in sorted(FUTURE_GROWTH_BROWSER_TESTS):
        specs.append({
            "title": title,
            "ok": True,
            "tests": [{
                "projectName": "chromium",
                "status": "expected",
                "results": [{"status": "passed"}],
            }],
        })
    return {"stats": {"expected": 2, "skipped": 0, "unexpected": 0, "flaky": 0}, "suites": [{"specs": specs}]}


class FutureGrowthBrowserReportTests(unittest.TestCase):
    def test_both_named_synthetic_cases_must_pass_in_chromium(self):
        verify_future_growth_browser_report(valid_report())

    def test_same_count_with_a_different_test_identity_fails(self):
        report = valid_report()
        report["suites"][0]["specs"][0]["title"] = "a different skipped regression"
        with self.assertRaisesRegex(RuntimeError, "test identities differ"):
            verify_future_growth_browser_report(report)

    def test_skipped_synthetic_case_fails_even_with_two_reported_tests(self):
        report = valid_report()
        report["stats"].update(expected=1, skipped=1)
        spec = report["suites"][0]["specs"][0]
        spec.update(ok=False, tests=[{"projectName": "chromium", "status": "skipped", "results": [{"status": "skipped"}]}])
        with self.assertRaisesRegex(RuntimeError, "skipped tests"):
            verify_future_growth_browser_report(report)

    def test_synthetic_case_in_wrong_browser_project_fails(self):
        report = valid_report()
        report["suites"][0]["specs"][0]["tests"][0]["projectName"] = "firefox"
        with self.assertRaisesRegex(RuntimeError, "exactly once in Chromium"):
            verify_future_growth_browser_report(report)


if __name__ == "__main__":
    unittest.main()
