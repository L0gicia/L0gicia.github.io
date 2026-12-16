#!/usr/bin/env bash
set -euo pipefail

bash scripts/validate_production.sh
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter \
  --config _config.yml,_config.browser-tests.yml,_config.styleguide.yml \
  --destination _site-browser
npm run test:all
