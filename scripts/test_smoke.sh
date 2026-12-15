#!/usr/bin/env bash
set -euo pipefail

JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter \
  --config _config.yml,_config.browser-tests.yml,_config.styleguide.yml \
  --destination _site-browser
PLAYWRIGHT_SITE_DIR=_site-browser npx playwright test --project=chromium \
  --grep 'coursework filters remain functional|JavaScript-disabled mobile navigation|WCAG 2.2 AA accessibility'
