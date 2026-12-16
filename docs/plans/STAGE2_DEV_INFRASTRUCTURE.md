# Stage 2 — Development infrastructure

Status: implementation in progress on `codex/stage2-dev-infrastructure`. This work is limited to reproducible setup, measured validation infrastructure, diagnostics, and bounded workflow reliability. It does not change academic content, design, CV mode, dependency versions, or security/protection settings.

## Baseline and acceptance

Start from freshly fetched `origin/master`; preserve the required check names, exact pinned browser projects, locked inputs, fail-closed acceptance, and Pages least privilege. Record local toolchain versions and representative successful hosted timings before changing workflows. Reproduce at least one missing or mismatched setup prerequisite in this executor. Do not claim a performance gain without comparable, repeatable evidence.

Use the repository's Ruby, Node, and Python runtime files with `Gemfile.lock`, `package-lock.json`, and `requirements-cv.txt`; document the TeX Live/Poppler system prerequisites and browser installation command. Fail with actionable setup diagnostics before installing dependencies when runtimes or PDF tools are absent. Bound workflow jobs and retry transient apt network failures without changing package feeds. Keep every browser project and acceptance gate intact.

## Evidence checkpoint (2026-12-16)

- Fresh `origin/master`: `cbebc81d9e72b6ef5766a59e209fe227031eb94f`; origin is `https://github.com/L0gicia/L0gicia.github.io.git`; ordinary `gh auth status` confirmed the `L0gicia` account.
- Before changes, local Ruby and Bundler were absent, Node was `v24.22.3` (expected 22.x), Python was `3.12.14`, TeX/Poppler were present, and the installed PyYAML was `6.0.3` (lock requirement `6.0.4`). The workspace initially had no project-local Playwright; `npm ci` restored the exact locked package and completed in about three seconds using an isolated cache.
- The setup entry point was run and correctly stopped before dependency installation with explicit Ruby-missing and Node-version-mismatch diagnostics. Therefore full local Ruby/Jekyll/PDF/browser acceptance remains unavailable here.
- Successful comparable master validation runs: #49705328295 completed 7m24s from workflow event to aggregate finish (quality 1m18s, Chromium 3m58s, Firefox 3m25s, WebKit plus iPhone 5m46s); #49708612944 completed 7m45s from workflow event to aggregate finish (quality 2m00s, Chromium 3m48s, Firefox 3m20s, WebKit plus iPhone 5m32s). Recorded job windows overlap after the quality dependency. This small sample has substantial engine variance and no runner queue/cache normalization; no speedup is established.
- The deployment apt install previously lacked retries/timeouts while the validation apt step already used them. PR changes apply the existing bounded retry policy to deployment package retrieval and add generous job timeouts. The #64 runner's Microsoft feed HTTP 403 was transient on a fresh runner; no feed or source configuration was changed.

Final exact-head PR, hosted check, deployment, and post-merge evidence will be recorded in `docs/TASKS.md` and `docs/HANDOFF.md` after they exist.
