# Testing and Evidence

Use Ubuntu 24.04 (or a compatible Linux host), Ruby 3.2, Node 22, and Python 3.12, as recorded in `.ruby-version`, `.node-version`, and `.python-version`. `package-lock.json`, `Gemfile.lock`, and `requirements-cv.txt` pin dependency inputs; do not substitute `npm install` for `npm ci`. TeX Live and Poppler are system prerequisites for CV/PDF checks. With those runtimes and `pdflatex`, `pdftotext`, and `pdfinfo` installed, run `bash scripts/setup_local.sh` for Ruby, Python, Node, Playwright package, browser, and browser-library setup. Browser installation uses `--with-deps` and requires package-install privileges. The script checks prerequisite versions before installing dependencies and reports all missing or mismatched prerequisites together.

For an unprivileged development environment, run `bash scripts/setup_local.sh --non-browser`. It reuses the same pinned runtimes and lockfiles and installs only Bundler, Python requirements, and npm packages; it does not check for TeX/Poppler or invoke browser/system package installation. This mode does not provide Linux browser libraries or browser engines and does not establish full local browser readiness. CV/PDF and strict Jekyll validation still need the documented TeX/Poppler tools; browser acceptance remains the full setup or hosted CI. The default setup remains the complete path.

### Task-local launcher and npm cache recovery

Use this only when the pinned Ruby runtime works but the generated `bundle` executable's shebang points to a missing interpreter. First activate the intended Ruby runtime as that environment normally requires. This creates a temporary launcher that selects the Bundler version recorded in `Gemfile.lock`, without editing the lockfile, generated launcher, saved environment, or repository configuration:

```sh
locked_bundler="$(awk '/^BUNDLED WITH$/ { getline; print $1 }' Gemfile.lock)"
locked_ruby="$(command -v ruby)"
test -n "$locked_bundler" && test -x "$locked_ruby"
launcher_dir="$(mktemp -d)"
export LOCKED_BUNDLER_VERSION="$locked_bundler"
export LOCKED_RUBY="$locked_ruby"
cat >"$launcher_dir/bundle" <<'SH'
#!/bin/sh
exec "$LOCKED_RUBY" -e 'gem "bundler", ENV.fetch("LOCKED_BUNDLER_VERSION"); load Gem.bin_path("bundler", "bundle")' -- "$@"
SH
chmod +x "$launcher_dir/bundle"
PATH="$launcher_dir:$PATH"
export PATH
bundle --version
bundle check
```

Proceed only if the reported Bundler version matches `BUNDLED WITH` and `bundle check` succeeds. This wrapper is task-local; it does not repair a saved environment or guarantee future tasks activate the same Ruby runtime. If Ruby itself cannot run, or the lockfile's Bundler version is not installed, stop and repair the runtime/bootstrap through the environment's normal owner-managed setup. Do not change the lockfile or substitute another Bundler version.

If `npm ci` fails because its configured cache directory is unavailable or unwritable, retry once with a writable task-local cache while keeping the repository lockfile authoritative:

```sh
npm_config_cache="$(mktemp -d)/npm-cache" npm ci
```

This affects only that command's cache location. It does not change npm configuration or `package-lock.json`. If the retry still fails, retain the error and stop rather than switching to `npm install` or relaxing integrity checks.

For manual setup, run `bundle install`, `python3 -m pip install -r requirements-cv.txt`, `npm ci`, and `npm run setup:browsers` after installing the pinned runtimes and TeX Live/Poppler. The hosted workflows use the same runtime families and lockfiles. The setup script does not change system package sources or install runtimes from third-party feeds.

## Command tiers

| Command | What it does | Prerequisite and limitation |
|---|---|---|
| `npm run setup:browsers` | Installs pinned Playwright engines and system libraries. | Requires a supported Linux host with package-install privileges. |
| `npm run test:quick` | Runs academic/content synchronization and compiled-JavaScript consistency checks. | Does not build Jekyll or launch a browser. |
| `npm run validate:non-browser` | Runs CV source/PDF checks, content/sync/schema/workflow pins, JS consistency, strict production Jekyll, routes/links, production fixture exclusion, and the non-browser synthetic-growth pipeline. | Requires pinned Ruby/Node/Python dependencies plus TeX Live and Poppler. It does not launch browsers or replace `validate:full`; browser acceptance still requires all four projects and hosted required checks. |
| `npm run test:setup-modes` | Uses mocked executables to prove setup mode selection and command boundaries. | Narrow script-selection proof only; it does not install dependencies or validate the toolchain. |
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

The existing artifact-reuse workflow retained all four Playwright projects. Historical runs #49470264577 and #49514021334 took 9m16s and 9m22s end-to-end. Planning PR #47 run #49564229051 took 8m57s; documentation PR #48 run #49566978066 took 8m58s. Final required run #49587326902 on merged commit `5e68899` completed in 7m13s: quality 1m56s, Chromium 2m15s, Firefox 2m33s, WebKit/iPhone 5m00s, and aggregate 7s. Manual acceptance run #49588952327 completed in 7m36s. These are hosted wall times, excluding any claim about queue wait; observed values vary by run. The prior split-matrix sample's summed runner occupancy and wall-time tradeoff are retained in its history above; parallelization can use more aggregate runner time even as wall time falls.

The quick, smoke, performance and capture tiers have not been assigned guaranteed durations. Manual run #49588952327 passed quick validation and the focused smoke tier (3 browser tests passed in 9.2 seconds; smoke build took 3.073 seconds). It captured 60 candidate screenshots in artifact #16904881484 and a three-run performance report in artifact #16903487156. On that run, candidate LCP medians improved from deployed-master medians by 13.64–66.67% across the six route/cache cases; CLS remained zero. Resource-byte comparison is explicitly limited: the candidate used an uncompressed local HTTP preview while the deployed reference used GitHub Pages compression, so their cross-host byte deltas do not show a like-for-like regression. The report records environment, requests, byte counts, LCP/CLS and synthetic interaction ranges; only absolute candidate budgets are meaningful for size. Hosted workflow artifacts retain browser reports and failure evidence for seven days; these artifacts are review aids, not backups.

## Future-maintenance hosted capture

After PR #58 merged as `c513af2b6ce7ce42482136240aaf738732060178`, the Pages deployment and exact artifact/live verifier passed in [run #49675044243](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49675044243). It checked 28 routes, navigation, HTML, first-party assets, PDFs and fixture exclusion; deployed Chromium passed the navigation/filter/CV-download smoke. The updated monthly advisory passed on the same SHA in [run #49675692256](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49675692256): 17/17 selected external URLs returned HTTP 200, with no skipped/inconclusive results; an ambiguous planned Set Theory term was left for human review. The report artifact is [#16943092522](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49675692256/artifacts/16943092522). Its npm audit had 0 findings; outdated npm/Python/Bundler entries are proposals only and were not changed.

Manual capture [run #49676273366](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49676273366) passed the 3-test focused smoke tier (11.4 seconds), the full cross-browser matrix, visual controls, and the performance budgets. Candidate review screenshots are [artifact #16943512835](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49676273366/artifacts/16943512835); owner visual approval remains separate. [Performance report #16943188713](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49676273366/artifacts/16943188713) records three cold new-context runs and cache-enabled warm reloads for `/`, `/coursework/`, and `/cv/` against the deployed master at 1440×900 CSS pixels/DPR 1. Warm reloads transferred 0 bytes; candidate budgets passed, LCP/CLS and interactions are advisory. Candidate HTML/JS/CSS sizes were 19,500/104,027/89,916 bytes. Cold transfer-byte deltas of about 205–213% compare an uncompressed local candidate with compressed GitHub Pages and are not like-for-like. The report and raw JSON are retained in the linked artifact.

## Environment limitations and evidence rules

A Cloud workspace may lack Ruby/Bundler, TeX or browser system libraries. In such a workspace, record the exact unavailable tool and use the protected hosted checks for WebKit and Firefox; do not imply a local build passed or omit an engine. Separate local, hosted and live results. Preserve failures and distinguish failed, skipped, unrun and advisory checks. Never update candidate or historical screenshots automatically to clear a diff.

The pinned `npm run test:visual` suite compares selected primary-route candidates and verifies the Chromium pixel comparator with a deterministic labeled fixture; it proves an intentionally changed fixture is detected. Hosted CI first captures the deployed master reference with the same runner/browser into temporary storage, then compares the PR-built site. Checked-in candidates and same-run comparisons are technical only and remain separate from the owner-approved historical baseline. The optional capture workflow produces a larger unapproved review matrix.
