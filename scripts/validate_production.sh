#!/usr/bin/env bash
set -euo pipefail

# Shared production validation prefix. Keep the browser-specific build and
# Playwright tail in validate_full.sh; non-browser validation adds its own
# isolated non-browser synthetic-growth scenario after this prefix.
npm run check:cv
npm run validate:content
npm run check:js
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
npm run validate:links
python3 scripts/validate_styleguide.py production
