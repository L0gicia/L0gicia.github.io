#!/usr/bin/env bash
set -euo pipefail

# Run in a Codex environment setup step with permission to install system packages.
npm ci
npx playwright install --with-deps chromium firefox webkit
