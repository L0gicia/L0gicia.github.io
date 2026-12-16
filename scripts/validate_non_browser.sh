#!/usr/bin/env bash
set -euo pipefail

# Keep this sequence aligned with validate_full.sh. The second synthetic-growth
# phase is intentionally skipped by leaving RUN_SYNTHETIC_BROWSER unset; the
# scenario's strict schema/CV/Jekyll/routes/links/live checks still run.
npm run check:cv
npm run validate:content
npm run check:js
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
npm run validate:links
python3 scripts/validate_styleguide.py production
env -u RUN_SYNTHETIC_BROWSER python3 scripts/future_content_scenarios.py
