import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
ROUTINE_TYPES = {"minor", "patch"}
ECOSYSTEMS = {"bundler", "npm", "pip", "github-actions"}


class DependencyUpdatePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = yaml.safe_load((ROOT / ".github/dependabot.yml").read_text())
        cls.updates = {item["package-ecosystem"]: item for item in config["updates"]}

    def test_each_ecosystem_separates_routine_and_major_updates(self):
        self.assertEqual(ECOSYSTEMS, set(self.updates))
        for ecosystem, entry in self.updates.items():
            self.assertEqual("monthly", entry["schedule"]["interval"], ecosystem)
            self.assertEqual(3, entry["open-pull-requests-limit"], ecosystem)
            groups = entry["groups"]
            update_types = [set(group.get("update-types", [])) for group in groups.values()]
            self.assertIn(ROUTINE_TYPES, update_types, ecosystem)
            self.assertIn({"major"}, update_types, ecosystem)
            self.assertFalse(any("*" in group.get("patterns", []) and not group.get("update-types") for group in groups.values()), ecosystem)

    def test_playwright_mathjax_and_production_bundle_updates_stay_coordinated(self):
        npm_groups = self.updates["npm"]["groups"]
        expected = {
            "production-js": {"jquery", "plotly.js-dist-min"},
            "mathjax": {"mathjax", "@mathjax/mathjax-newcm-font"},
            "playwright": {"@axe-core/playwright", "@playwright/test", "playwright"},
        }
        for family, packages in expected.items():
            routine = npm_groups[f"{family}-patch-minor"]
            major = npm_groups[f"{family}-major"]
            self.assertEqual(packages, set(routine["patterns"]))
            self.assertEqual(packages, set(major["patterns"]))
            self.assertEqual(ROUTINE_TYPES, set(routine["update-types"]))
            self.assertEqual({"major"}, set(major["update-types"]))

    def test_remaining_npm_tools_have_explicit_coverage(self):
        npm_groups = self.updates["npm"]["groups"]
        packages = {"onchange", "uglify-js"}
        self.assertEqual(packages, set(npm_groups["other-npm-patch-minor"]["patterns"]))
        self.assertEqual(packages, set(npm_groups["other-npm-major"]["patterns"]))


if __name__ == "__main__":
    unittest.main()
