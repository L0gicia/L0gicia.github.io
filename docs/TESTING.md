# Testing and Evidence

Use the pinned dependency inputs: `npm ci`, `bundle install`, and `python3 -m pip install -r requirements-cv.txt`. Browser tests use the exact Playwright and Axe versions in `package-lock.json`. The hosted workflows currently use Ubuntu 24.04, Ruby 3.2, Node 22, Python 3.12, TeX Live and Poppler. `npm run setup:browsers` installs Chromium, Firefox, WebKit and Linux browser libraries; it requires system package privileges.

## Command tiers

| Command | What it does | Prerequisite and limitation |
|---|---|---|
| `npm run setup:browsers` | Installs pinned Playwright engines and system libraries. | Requires a supported Linux host with package-install privileges. |
| `npm run test:quick` | Runs academic/content synchronization and compiled-JavaScript consistency checks. | Does not build Jekyll or launch a browser. |
| `npm run test:smoke` | Builds the test site, then runs focused Chromium filter, no-JavaScript navigation and axe checks. | Requires Ruby/Bundler, npm dependencies and Chromium. This is a partial suite. |
| `npm run test:accessibility` | Builds the test site and runs the primary-page WCAG 2.2 AA/axe assertions in Chromium. | Automated findings do not establish complete WCAG conformance or replace human review. |
| `npm run test:all` | Runs the full browser suite against `_site-browser`, including Chromium, WebKit, Firefox and iPhone-sized WebKit. | Build `_site-browser` with the browser-test and styleguide configs first, and install every engine. Never skip a failing engine. The iPhone project is emulation. |
| `npm run capture:review` | Writes a full-page candidate capture matrix to `.artifacts/review-candidate/`. | Build `_site-browser`; use the pinned Chromium setup. Captures are candidate references, not owner approval. |
| `npm run test:performance` | Compares three cold/warm runs of homepage/coursework/CV resources and LCP/CLS between deployed master and the current browser-test build; measures synthetic sidebar/navigation/filter durations and writes JSON/Markdown to `.artifacts/performance/`. | Build `_site-browser`; use pinned Chromium and network access to deployed master. Third-party resources are blocked, no network throttling is applied, and timings are lab proxies. |
| `npm run validate:full` | Runs CV, content, JS, strict production Jekyll, internal links, fixture exclusion, then builds the browser-test site and runs all browsers. | Full local prerequisites above. The hosted required checks are the authoritative merge gate. |
| `npm run verify:live` | Compares the extracted same-run deployment artifact with live routes/assets/PDFs and runs the Chromium live-navigation/filter/CV smoke. | Set `LIVE_SITE_URL`, `DEPLOY_SHA`, and `DEPLOY_ARTIFACT_DIR` to values from the exact deployment. It cannot establish physical-device or assistive-technology behavior. |
| `npm run audit:monthly` | Runs the bounded external-link and date-aware academic metadata advisory. | Network access is required for up to 60 URLs; external failures are advisory. The scheduled/manual workflow also captures dependency advisory/version reports. |

For the all-browser site, use:

```sh
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter \
  --config _config.yml,_config.browser-tests.yml,_config.styleguide.yml \
  --destination _site-browser
```

The development showcase and synthetic records are confined to `_site-browser`; the normal production build is `_site`. Never deploy `_site-browser` or use it as a production artifact. Run `npm run validate:links` against the production `_site` output.

## Hosted timing evidence

The existing artifact-reuse workflow retained all four Playwright projects. Historical runs #49470264577 and #49514021334 took 9m16s and 9m22s end-to-end. Planning PR #47 run #49564229051 took 2m07s for quality plus 6m50s for browser regression (8m57s); documentation PR #48 run #49566978066 took 1m51s plus 7m07s (8m58s). The split matrix run #49584851594 at commit `1a48e8c` completed in 6m27s: quality 1m45s, Chromium 2m24s, Firefox 2m33s, WebKit/iPhone 4m21s, and aggregate 12s. The aggregate recorded 27 Chromium, 27 Firefox, and 54 WebKit/iPhone project tests (91s, 114s, and 210s test execution respectively). Summed runner occupancy was 11m15s versus 8m58s on PR #48, about 25% more runner time for about 28% lower wall time; saved npm/browser caches were hits. This sample shows the parallelization tradeoff, not a universal speed guarantee. Queue time is excluded. Newest follow-up workflow/reporting changes still require their own hosted rerun.

The quick, smoke, performance and capture tiers have not been assigned guaranteed durations. The authorized hosted manual workflow measures quick and smoke command duration, performance comparison time and the matrix/test wall time; report their observed duration, conditions and limitations instead of promising a target. The performance report includes three-run min/median/max ranges for deployed-master baseline and current candidate. Hosted workflow artifacts retain browser reports and failure evidence for seven days; these artifacts are review aids, not backups.

## Environment limitations and evidence rules

A Cloud workspace may lack Ruby/Bundler, TeX or browser system libraries. In such a workspace, record the exact unavailable tool and use the protected hosted checks for WebKit and Firefox; do not imply a local build passed or omit an engine. Separate local, hosted and live results. Preserve failures and distinguish failed, skipped, unrun and advisory checks. Never update candidate or historical screenshots automatically to clear a diff.

The pinned `npm run test:visual` suite compares selected primary-route candidates and verifies the Chromium pixel comparator with a deterministic labeled fixture; it proves an intentionally changed fixture is detected. Hosted CI first captures the deployed master reference with the same runner/browser into temporary storage, then compares the PR-built site. Checked-in candidates and same-run comparisons are technical only and remain separate from the owner-approved historical baseline. The optional capture workflow produces a larger unapproved review matrix.
