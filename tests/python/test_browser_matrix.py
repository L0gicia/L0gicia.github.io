import tempfile
import unittest
from pathlib import Path

from scripts.check_browser_matrix import EXPECTED, check_results
from scripts.record_playwright_result import record


class BrowserMatrixGateTests(unittest.TestCase):
    def create_results(self, root, projects=None, statuses=None):
        projects = projects or {name: value for name, value in EXPECTED.items()}
        statuses = statuses or {name: "success" for name in EXPECTED}
        for group in EXPECTED:
            folder = root / f"browser-result-{group}"
            folder.mkdir(exist_ok=True)
            (folder / "status.txt").write_text(statuses.get(group, "success"))
            (folder / "projects.txt").write_text(" ".join(projects.get(group, set())))
            (folder / "duration-seconds.txt").write_text("10")
            (folder / "total-tests.txt").write_text("25")
            (folder / "skipped-tests.txt").write_text("0")
            (folder / "unexpected-tests.txt").write_text("0")
            (folder / "flaky-tests.txt").write_text("0")

    def test_all_expected_projects_and_results_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.create_results(root)
            self.assertEqual([], check_results(root, "success"))

    def test_failed_missing_canceled_and_any_skipped_tests_block_gate(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.create_results(root, statuses={"firefox": "failure"}, projects={"webkit": {"webkit"}})
            errors = check_results(root, "failure")
            self.assertTrue(any("not 'success'" in error for error in errors))
            self.assertTrue(any("firefox result status" in error for error in errors))
            self.assertTrue(any("webkit-iphone17" in error for error in errors))
            (root / "browser-result-chromium" / "skipped-tests.txt").write_text("2")
            self.assertTrue(any("reported 2 skipped-tests" in error for error in check_results(root, "failure")))
            (root / "browser-result-chromium").rename(root / "missing-chromium")
            errors = check_results(root, "cancelled")
            self.assertTrue(any("missing browser result artifact for chromium" in error for error in errors))

    def test_playwright_json_counts_skipped_and_failed_results(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "report.json"
            source.write_text('{"stats":{"expected":20,"skipped":1,"unexpected":2,"flaky":0}}')
            record(source, root / "browser-result-chromium", "chromium", "chromium", "success", "12")
            self.assertEqual("23", (root / "browser-result-chromium/total-tests.txt").read_text().strip())
            self.assertEqual("1", (root / "browser-result-chromium/skipped-tests.txt").read_text().strip())


if __name__ == "__main__":
    unittest.main()
