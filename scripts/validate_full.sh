#!/usr/bin/env bash
set -euo pipefail

npm run check:cv
npm run validate:content
npm run check:js
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
npm run validate:links
python3 scripts/validate_styleguide.py production
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter \
  --config _config.yml,_config.browser-tests.yml,_config.styleguide.yml \
  --destination _site-browser
npm run test:all
