#!/usr/bin/env bash
set -euo pipefail

# The production prefix is shared with validate_full.sh. Synthetic growth is
# isolated and intentionally runs without its browser phase here.
bash scripts/validate_production.sh
env -u RUN_SYNTHETIC_BROWSER python3 scripts/future_content_scenarios.py
