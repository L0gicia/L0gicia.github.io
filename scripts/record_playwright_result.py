#!/usr/bin/env python3
"""Persist machine-readable outcomes for one browser matrix job."""
import argparse
import json
from pathlib import Path


def record(json_path: Path, output: Path, group: str, projects: str, status: str, duration: str) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "group.txt").write_text(group + "\n", encoding="utf-8")
    (output / "projects.txt").write_text(projects + "\n", encoding="utf-8")
    (output / "status.txt").write_text(status + "\n", encoding="utf-8")
    (output / "duration-seconds.txt").write_text(duration + "\n", encoding="utf-8")
    try:
        report = json.loads(json_path.read_text(encoding="utf-8"))
        stats = report["stats"]
        values = {
            "total-tests.txt": sum(int(stats.get(key, 0)) for key in ("expected", "skipped", "unexpected", "flaky")),
            "skipped-tests.txt": int(stats.get("skipped", 0)),
            "unexpected-tests.txt": int(stats.get("unexpected", 0)),
            "flaky-tests.txt": int(stats.get("flaky", 0)),
        }
    except (OSError, ValueError, KeyError, TypeError):
        values = {"total-tests.txt": 0, "skipped-tests.txt": 0, "unexpected-tests.txt": 1, "flaky-tests.txt": 0}
    for name, value in values.items():
        (output / name).write_text(f"{value}\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--group", required=True)
    parser.add_argument("--projects", required=True)
    parser.add_argument("--status", required=True)
    parser.add_argument("--duration", required=True)
    args = parser.parse_args()
    record(args.json, args.output, args.group, args.projects, args.status, args.duration)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
