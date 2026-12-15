#!/usr/bin/env python3
"""Fail the protected browser gate when a matrix leg/project is missing or failed."""
import argparse
import os
from pathlib import Path


EXPECTED = {"chromium": {"chromium"}, "firefox": {"firefox"}, "webkit": {"webkit", "webkit-iphone17"}}
# The two synthetic-growth-only tests are intentionally skipped on the ordinary
# production-site fixture. WebKit runs both desktop and iPhone projects.
EXPECTED_SKIPS = {"chromium": 2, "firefox": 2, "webkit": 4}


def check_results(root: Path, matrix_result: str) -> list[str]:
    errors = []
    if matrix_result != "success":
        errors.append(f"browser matrix result is {matrix_result!r}, not 'success'")
    for group, expected_projects in EXPECTED.items():
        folder = root / f"browser-result-{group}"
        if not folder.is_dir():
            errors.append(f"missing browser result artifact for {group}")
            continue
        try:
            status = (folder / "status.txt").read_text(encoding="utf-8").strip()
            projects = set((folder / "projects.txt").read_text(encoding="utf-8").split())
        except OSError as error:
            errors.append(f"incomplete result marker for {group}: {type(error).__name__}")
            continue
        if status != "success":
            errors.append(f"{group} result status is {status!r}")
        missing = expected_projects - projects
        if missing:
            errors.append(f"{group} is missing expected project(s): {', '.join(sorted(missing))}")
        try:
            duration = float((folder / "duration-seconds.txt").read_text(encoding="utf-8").strip())
            if duration <= 0:
                errors.append(f"{group} has no positive test execution duration")
        except (OSError, ValueError):
            errors.append(f"{group} has no valid test execution duration")
        for name in ("total-tests.txt", "skipped-tests.txt", "unexpected-tests.txt", "flaky-tests.txt"):
            try:
                count = int((folder / name).read_text(encoding="utf-8").strip())
            except (OSError, ValueError):
                errors.append(f"{group} has no valid {name} result")
                continue
            if name == "total-tests.txt" and count <= 0:
                errors.append(f"{group} ran no tests")
            if name == "skipped-tests.txt" and count != EXPECTED_SKIPS[group]:
                errors.append(f"{group} reported {count} skipped-tests; expected exactly {EXPECTED_SKIPS[group]} synthetic-only tests")
            elif name != "total-tests.txt" and name != "skipped-tests.txt" and count != 0:
                errors.append(f"{group} reported {count} {name.removesuffix('.txt')}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--matrix-result", required=True)
    args = parser.parse_args()
    errors = check_results(args.results, args.matrix_result)
    if errors:
        raise SystemExit("Browser regression aggregate failed:\n" + "\n".join(f"- {error}" for error in errors))
    print(f"All expected browser engines and projects passed for commit {os.environ.get('GITHUB_SHA', 'local')}.")
    for group in EXPECTED:
        duration = float((args.results / f"browser-result-{group}" / "duration-seconds.txt").read_text(encoding="utf-8").strip())
        folder = args.results / f"browser-result-{group}"
        total = (folder / "total-tests.txt").read_text(encoding="utf-8").strip()
        print(f"- {group}: {total} tests, {duration}s test execution (runner setup and queue excluded)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
