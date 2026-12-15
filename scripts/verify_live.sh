#!/usr/bin/env bash
set -euo pipefail
: "${LIVE_SITE_URL:?Set LIVE_SITE_URL to the deployed site root}"
: "${DEPLOY_SHA:?Set DEPLOY_SHA to the exact deployed 40-character commit}"
: "${DEPLOY_ARTIFACT_DIR:?Set DEPLOY_ARTIFACT_DIR to the extracted same-run Pages artifact}"
python3 scripts/verify_deployment.py --artifact "$DEPLOY_ARTIFACT_DIR" --origin "$LIVE_SITE_URL" --sha "$DEPLOY_SHA"
LIVE_SITE_URL="$LIVE_SITE_URL" npx playwright test --config playwright.deployment.config.js
