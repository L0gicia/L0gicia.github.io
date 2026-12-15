# Sustainability, Security and Portability

## Monthly advisory

The `Monthly maintenance advisory` workflow runs on the first day of each month at 12:17 UTC and supports manual dispatch. It uses the canonical `_config.yml` origin/base path, scans public-facing page, record and resource metadata, caps external URL checks at 60 and uses bounded two-attempt requests with an eight-second timeout and one-second pacing. It reports confirmed 404/410 candidates, access/authentication responses, rate limits, transient server failures, network timeouts, skipped links and incomplete tools separately. External outcomes are advisory; internal generated-link failures remain blocking in ordinary validation. Reports are retained for 14 days and no academic facts, dependencies or issues are changed automatically.

The coursework date review recognizes Berkeley Spring, Summer and Fall term labels. It uses deliberately late season-end calendar proxies (May 31, August 31 and December 31) plus a 60-day grace period; these are conservative review thresholds, not official Berkeley term dates. Unrecognized or ambiguous formats are reported for manual review without an accuracy judgment. Explicit profile/CV update markers older than 18 months and expected graduation months over three months in the past prompt a review only; elapsed time is not treated as an error. The date is injectable for deterministic tests.

The workflow also records content validation, `npm audit`, npm/Python outdated package reports and Bundler outdated output. Valid audit data with findings is distinguished from a tool that did not produce a usable report; outdated versions are not called vulnerabilities. No separate registry-wide deprecation scanner is used. npm/pip/Bundler advisory results do not replace GitHub's repository security alerts. Reports are advisory, and scheduled workflows can be delayed or disabled for inactive repositories.

## Dependency policy and current triage

`.github/dependabot.yml` opens monthly grouped proposals for Bundler, npm, Python and GitHub Actions. There is no automatic merge. Review compatibility, license and workflow/deployment changes and require ordinary checks. Open routine proposals are listed with recommendations in `docs/HANDOFF.md`; this initiative does not merge them. The current final-acceptance branch removes the unreferenced development-only `jslint` dependency that pulled vulnerable `glob@7.1.7`; `npm audit` on its updated lockfile reports 0 findings (0 high/critical before removal; 2 moderate through this chain before removal). The hosted required checks and production deployment must pass before treating the change as released. No routine Dependabot PR is merged.

GitHub security alerts and security updates depend on owner-level repository settings and provider permissions. The connected integration previously returned 403 for those settings. No settings have been inspected or changed in this initiative; an owner must review the repository's Dependency graph, Dependabot alerts and Dependabot security updates. This is not a comprehensive security clearance.

## Portability and recovery

CV generation, internal-link checks and redirect validation read the canonical site origin/base path from configuration. `validate_internal_links.js` supports `SITE_CONFIG` for alternate-origin/base-path validation; earlier alternate-origin validation covered 933 internal references. The deployment verifier accepts a deployment root that includes a base path, checks rendered route HTML and assets against the exact Pages artifact, and has deterministic positive/negative tests. GitHub Pages deployment additionally runs a pinned Chromium smoke for live navigation, coursework filtering and the CV PDF link.

`Gemfile.lock`, `package-lock.json` and `requirements-cv.txt` are tracked. `npm ci` and the locked Ruby/Python inputs make dependency resolution more repeatable, but operating-system, TeX and hosted runner versions mean builds are not claimed byte-identical. Hosted workflows use Ubuntu 24.04, Ruby 3.2, Node 22 and Python 3.12. See `docs/RECOVERY.md` for clean restoration, owner-managed independent backups, build and protected rollback. GitHub Actions artifacts expire and are not backups; the owner has not created an independent backup as part of this task.

## Deployment and privacy

The Pages workflow builds the CV and production site from one commit, publishes the Pages artifact, then verifies primary pages, relevant detail pages, generated redirect aliases, exact deployed HTML, versioned CSS/JavaScript and linked stylesheets/scripts, all PDFs including the CV, configured path prefix and production-only fixture exclusion against that same artifact. Bounded retries distinguish a pending/inconclusive propagation result from a mismatch. A live Chromium check exercises primary navigation, filters and the PDF download link. Physical-device and assistive-technology behavior is still separate.

The workflow preserves least privilege: read-only content permissions for build/verify and `pages: write` plus `id-token: write` only for deployment. This initiative does not change repository permissions, security settings, Pages configuration, the domain, analytics, cookies, local storage or third-party integrations. The existing site disclosure remains authoritative. Opted-in MathJax pages still contact jsDelivr; ordinary pages do not request that renderer. A previously measured 961,702-byte identity-encoded MathJax script was removed from ordinary pages by page-scoped loading; this is an historical resource-size measurement, not a compressed-transfer claim.

## Feature freeze

After final acceptance, favor curated academic content updates, reviewed dependency/security maintenance, confirmed defects, accessibility corrections and activation of existing capabilities when needed. Do not activate new sections, change approved academic facts or pursue speculative infrastructure without a separately authorized task.
